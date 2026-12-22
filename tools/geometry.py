#!/usr/bin/env python3
"""Derived sizes and dimension checks (v4). Frame: x across, y up, z out from the steel (z = 0)."""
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
def to_model(x, z): return (x - CX, z - CZ)
SX, SY = to_model(*P["spool_hub_xz"]); SR = P["spool_diameter"] / 2
TABLE_Y = SY - P["table_below_spool_centre"]
FLOOR = -YO + T
BX0, BX1 = P["basket_x"]; BTOP = FLOOR + P["basket_h"]
R0, R1 = to_model(P["recess_x"][0], P["recess_z"][0]), to_model(P["recess_x"][1], P["recess_z"][1])
def rect_gap(px, py):
    return math.hypot(max(abs(px) - XO, 0), max(abs(py) - YO, 0)) if abs(px) > XO or abs(py) > YO else -min(XO - abs(px), YO - abs(py))
def checks():
    c = []
    def ge(n, v, lo): c.append({"check": n, "value": round(v, 2), "min": lo, "ok": v >= lo - 1e-6})
    hr = P["screw_head_d"] / 2
    ge("frame edge to nearest border screw head", min(rect_gap(*to_model(*s)) for s in P["border_screws_xz"]) - hr, 1)
    seg = [(a[0] + (b[0] - a[0]) * i / 200, a[1] + (b[1] - a[1]) * i / 200) for a, b in P["corner_slots_xz"] for i in range(201)]
    ge("frame edge to corner-slot screw head, anywhere in the slot", min(rect_gap(*to_model(*s)) for s in seg) - hr, 1)
    p0, p1 = to_model(P["panel_x"][0], P["panel_z"][0]), to_model(P["panel_x"][1], P["panel_z"][1])
    ge("hand holds inside the panel edge", min(-p0[0], p1[0]) - XO - P["nub_out"], 0)
    ge("hand holds clear of the side joints", P["nub_y"] - P["nub_len"]/2 - P["lap_len"] - P["lap_end_gap"], 2)
    ge("hand holds clear of the rounded corners", YO - P["corner_r"] - P["nub_y"] - P["nub_len"]/2, 5)
    ge("finger gap behind the hand holds", P["nub_z0"], 15)
    ge("walls land on steel: sides", XO - T - max(-R0[0], R1[0]), 1)
    ge("walls land on steel: top and bottom", YO - T - max(R1[1], -R0[1]), 1)
    ge("20 discs", len(DISCS), 20)
    ge("plastic each side of a disc", T / 2 - DR, 1.1)
    ge("discs land fully on steel", min(XO - T / 2 - DR - max(-R0[0], R1[0]), YO - T / 2 - DR - max(R1[1], -R0[1])), 1.5)
    ge("discs clear of the glued joints", min(P["discs_top_bottom_x"] + P["discs_side_y"]) - DR - P["lap_len"] - P["lap_end_gap"], 2)
    ge("rim overlaps the window", min(WX - (XO - RIM), WY - (YO - RIM)), 5)
    tol = P["window_tol"]
    ge("largest sheet still drops between the walls (total gap)", 2 * min(RX1 - WX, RY1 - WY) - tol, 0.5)
    ge("smallest sheet, pushed to one side, still covered by the rim", RIM - T - 2 * max(RX1 - WX, RY1 - WY) - tol, 2)
    ge("glue stop sits beyond the smallest sheet's edge", P["capillary_n"] - T - 2 * max(RX1 - WX, RY1 - WY) - tol, 0.3)
    ge("window fits an A3 sheet (long, short side spare)", min(420 - P["window_w"], 297 - P["window_h"]), 0)
    ge("rim reaches past the steel opening's edge line", min(RIM - T, 99), 5)
    bz0, bz1 = P["basket_z"]
    ge("basket to window", ZW0 - bz1, 2)
    ge("basket clear of the steel", bz0, 0.5)
    ge("baskets to a 200 mm spool", min(math.hypot(s*BX0 - SX, BTOP - SY) for s in (-1, 1)) - SR, P["basket_spool_gap"])
    ge("basket to the side wall", XO - T - BX1, 1)
    ge("baskets clear of the rounded inside corners", (XO - P["corner_r"]) - BX1, 0)
    ge("lap wall left on the receiving side", T - P["lap_t"] - P["lap_gap"], 1.5)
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
