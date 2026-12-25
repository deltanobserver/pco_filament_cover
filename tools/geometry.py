#!/usr/bin/env python3
"""Derived sizes and dimension checks (v6). Frame: x across, y up, z out from the steel (z = 0)."""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
P = json.loads((ROOT / "design" / "parameters.json").read_text())
XO, YO = P["outer_w"] / 2, P["outer_h"] / 2
CX, CZ = sum(P["recess_x"]) / 2, P["frame_centre_z"]      # panel point under the frame centre
T, RIM = P["wall"], P["rim"]
ZW0 = P["inner_depth"]; ZW1 = ZW0 + P["window_t"]; ZT = ZW1 + P["lip_t"]
WX, WY = P["window_w"] / 2, P["window_h"] / 2
RX1, RY1 = XO - T, YO - T                                 # inner wall faces, which bound the window
DR, DD = P["disc"][0] / 2 + P["disc_clear"], P["disc"][1] + P["disc_clear"]      # pocket radius, depth
DISCS = [(s * x, t * (YO - T / 2)) for t in (1, -1) for x in P["discs_top_bottom_x"] for s in (-1, 1)] + \
        [(s * (XO - T / 2), t * y) for s in (-1, 1) for y in P["discs_side_y"] for t in (-1, 1)]
FIT = [d for d in DISCS if (abs(d[1]) > YO - T and abs(d[0]) in P["fit_top_bottom_x"]) or (abs(d[0]) > XO - T and abs(d[1]) in P["fit_side_y"])]
# Joints: tab side, screwed-in side, and which way along the axis the outer tab points.
JOINTS = {"top": ("Corner TL", "Corner TR", 1), "bottom": ("Corner BR", "Corner BL", -1),
          "left": ("Corner TL", "Corner BL", -1), "right": ("Corner TR", "Corner BR", -1)}
LEG = T - P["lap_t"] - P["lap_gap"]                       # inner leg, which the screw heads sit in
SEAT = T - P["cbore"][1]                                  # underside of the screw head, depth from the outside
TIP = SEAT - P["screw_len"]                               # screw tip, depth from the outside
INS0 = P["lap_t"] - P["insert_mouth"][1]; INS1 = INS0 - P["insert"][1]   # insert's near and far ends
INSB = P["lap_t"] - P["insert_hole_depth"]                # bottom of the insert hole
def to_model(x, z): return (x - CX, z - CZ)
SX, SY = to_model(*P["spool_hub_xz"]); SR = P["spool_diameter"] / 2
TABLE_Y = SY - P["table_below_spool_centre"]
FLOOR = -YO + T
BX0, BX1 = P["basket_x"]; BTOP = FLOOR + P["basket_h"]
R0, R1 = to_model(P["recess_x"][0], P["recess_z"][0]), to_model(P["recess_x"][1], P["recess_z"][1])
def rect_gap(px, py):                                      # distance outside the frame's rounded outline (negative = covered)
    q = P["corner_r"]; dx, dy = abs(px) - XO + q, abs(py) - YO + q
    return math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - q
def nub_gap(px, py):                                       # the same for the hand holds, seen from the front
    a, b, e = XO + P["nub_out"], P["nub_len"] / 2, P["nub_end_slope"]
    pts = [(XO, -b), (a, -b + e), (a, b - e), (XO, b)]; x, y = abs(px), py - P["nub_y"]
    def seg(p, q):
        t = max(0, min(1, ((x-p[0])*(q[0]-p[0]) + (y-p[1])*(q[1]-p[1])) / ((q[0]-p[0])**2 + (q[1]-p[1])**2)))
        return math.hypot(x-p[0]-t*(q[0]-p[0]), y-p[1]-t*(q[1]-p[1]))
    d = min(seg(p, q) for p, q in zip(pts, pts[1:]))
    return -d if XO <= x <= a and abs(y) <= b - e * (x - XO) / P["nub_out"] else d
def checks():
    c = []
    def ge(n, v, lo): c.append({"check": n, "value": round(v, 2), "min": lo, "ok": v >= lo - 1e-6})
    hr = P["screw_head_d"] / 2
    holes = [to_model(*s) for s in P["border_screws_xz"]]
    ge("panel screw holes left open by the frame", min(rect_gap(*h) for h in holes) - P["panel_hole_r"], 2)
    ge("panel screw holes left open by the hand holds", min(nub_gap(*h) for h in holes) - P["panel_hole_r"], 2)
    ge("screw heads clear of the hand holds", min(nub_gap(*h) for h in holes) - hr, 0.5)
    (sa, sb, srad), (nc, nrad) = P["slot_outline"], P["notch_outline"]
    ge("panel corner slots left open", min(rect_gap(sa[0]+(sb[0]-sa[0])*i/200, sa[1]+(sb[1]-sa[1])*i/200) for i in range(201)) - srad, 2)
    ge("panel top notches left open", rect_gap(*nc) - nrad, 2)
    ge("frame edge to nearest border screw head", min(rect_gap(*to_model(*s)) for s in P["border_screws_xz"]) - hr, 1)
    seg = [(a[0] + (b[0] - a[0]) * i / 200, a[1] + (b[1] - a[1]) * i / 200) for a, b in P["corner_slots_xz"] for i in range(201)]
    ge("frame edge to corner-slot screw head, anywhere in the slot", min(rect_gap(*to_model(*s)) for s in seg) - hr, 1)
    p0, p1 = to_model(P["panel_x"][0], P["panel_z"][0]), to_model(P["panel_x"][1], P["panel_z"][1])
    ge("hand holds inside the panel edge", min(-p0[0], p1[0]) - XO - P["nub_out"], 0)
    ge("hand holds clear of the side joints", P["nub_y"] - P["nub_len"]/2, 2)   # both side tabs point down
    ge("hand holds clear of the rounded corners", YO - P["corner_r"] - P["nub_y"] - P["nub_len"]/2, 5)
    ge("finger gap behind the hand holds", P["nub_z0"], 15)
    ge("wall width standing on steel: sides", min(T, XO - max(-R0[0], R1[0])), 13)
    ge("wall width standing on steel: top and bottom", min(T, YO - max(R1[1], -R0[1])), 13)
    ge("20 disc pockets", len(DISCS), 20); ge("12 discs fitted", len(FIT), 12)
    ge("plastic each side of a disc", T / 2 - DR, 1.1)
    ge("discs land fully on steel", min(XO - T / 2 - DR - max(-R0[0], R1[0]), YO - T / 2 - DR - max(R1[1], -R0[1])), 0.4)
    ge("discs clear of the joints", min(P["discs_top_bottom_x"] + P["discs_side_y"]) - DR - P["lap_len"] - P["lap_end_gap"], 2)
    ge("rim overlaps the window", min(WX - (XO - RIM), WY - (YO - RIM)), 5)
    tol = P["window_tol"]
    ge("largest sheet still drops between the walls (total gap)", 2 * min(RX1 - WX, RY1 - WY) - tol, 0.5)
    ge("smallest sheet, pushed to one side, still covered by the rim", RIM - T - 2 * max(RX1 - WX, RY1 - WY) - tol, 2)
    ge("window fits an A3 sheet (long, short side spare)", min(420 - P["window_w"], 297 - P["window_h"]), 0)
    ge("rim reaches past the steel opening's edge line", min(RIM - T, 99), 5)
    bz0, bz1 = P["basket_z"]
    ge("basket to window", ZW0 - bz1, 2)
    ge("basket clear of the steel", bz0, 0.5)
    ge("baskets to a 200 mm spool", min(math.hypot(s*BX0 - SX, BTOP - SY) for s in (-1, 1)) - SR, P["basket_spool_gap"])
    ge("basket to the side wall", XO - T - BX1, 1)
    ge("baskets clear of the rounded inside corners", (XO - P["corner_r"]) - BX1, 0)
    kh, kz, kw = P["key_h"], P["key_z"], P["key_h"] + P["key_crest"] / 2 + P["key_clear"]
    cr, mr = P["cbore"][0] / 2, P["insert_mouth"][0] / 2
    ge("screw heads below the surface", P["cbore"][1] - P["screw_head"][1], 0.3)
    ge("play round the screw heads (diameter)", P["cbore"][0] - P["screw_head"][0], 0.4)
    ge("plastic under the screw heads", LEG - P["cbore"][1], 3)
    ge("screw thread inside the insert", INS0 - max(TIP, INS1), 3)
    ge("screw tip to the bottom of its hole", TIP - INSB, 0.5)
    ge("plastic outside the insert hole, so nothing shows", INSB, 2)
    ge("room under the insert for melted plastic", INS1 - INSB, 0.4)
    ge("plastic between the key and the screw holes", min(abs(z - kz) for z in P["joint_screw_z"]) - kw - max(cr, mr), 2)
    ge("leg left behind the key groove", LEG - kh - P["key_tip_gap"], 4)
    ge("plastic from the screw holes to the leg and tab ends", min(P["joint_screw_u"], P["lap_len"] - P["joint_screw_u"]) - cr, 5)
    ge("screw heads clear of the window glue", ZW0 - max(P["joint_screw_z"]) - cr, 5)
    ge("screw holes clear of the back face", min(P["joint_screw_z"]) - cr, 4)
    q = P["corner_r"]; d = lambda n: q - math.hypot(q-n, q-n)          # corner of a square inset n, to the rounded outside
    ge("wall outside the window's square corner", d(T), 3)
    ge("rounded opening still overlaps the window corner", math.hypot(WX-(XO-RIM), WY-(YO-RIM)), 5)
    ge("gap under the cover to the table", -YO - TABLE_Y, 10)
    ge("bed: largest corner (long side)", P["bed_x"] - (XO + P["nub_out"] + P["lap_len"]), 5)
    ge("bed: largest corner (short side)", P["bed_y"] - (YO + P["lap_len"]), 5)
    ge("bed: basket", P["bed_x"] - (BX1 - BX0), 5)
    return c
if __name__ == "__main__":
    cs = checks()
    (ROOT / "design" / "derived_dimensions.json").write_text(json.dumps({"overall": [2 * XO, 2 * YO, ZT], 
        "aperture": [2 * (XO - RIM), 2 * (YO - RIM)], "spool_centre_xy": [round(SX, 2), round(SY, 2)], "checks": cs}, indent=1) + "\n")
    for k in cs: print("[ok]  " if k["ok"] else "[FAIL]", k["check"], k["value"], ">=", k["min"])
    print("overall", 2 * XO, 2 * YO, ZT, "spool", round(SX, 2), round(SY, 2))
    sys.exit(not all(k["ok"] for k in cs))
