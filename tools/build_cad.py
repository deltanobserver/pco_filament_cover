#!/usr/bin/env python3
"""Build the v3 cover as a SolidCraft command script from design/parameters.json.

The geometry constants come from gen_concepts.py (which reads parameters.json), so the
drawings, the dimension checks and the CAD all follow the same numbers. Change a value in
parameters.json, then run:

    python3 tools/build_cad.py            # writes cad/build/cover.json and expected.json
    tools/make_cad.sh                     # runs SolidCraft headless: .sc, STEP, STLs

Frame: x across the printer depth, y up, z out from the steel (z = 0 is the contact face).
n = distance inward from a wall's outer face.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_concepts as g  # noqa: E402

ROOT = g.ROOT
OUT = ROOT / "cad" / "build"
P = g.P

xo, yo, T, ZT = g.xo, g.yo, g.T, g.ZT
cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


def r(v):
    return round(v, 4)


def poly(plane, offset, pts, name):
    """Sketch one closed polyline on a plane. pts are sketch (u, v) coordinates."""
    c("sketch.create", plane=plane, offset=r(offset), name=name)
    c("sketch.line", points=[[r(u), r(v)] for u, v in pts], closed=True)
    c("sketch.finish")


def rect_pts(hx, hy, cx=0.0, cy=0.0):
    return [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]


def box(name, lo, hi, **kw):
    c("solid.box", length=r(hi[0] - lo[0]), width=r(hi[1] - lo[1]), height=r(hi[2] - lo[2]),
      center=[r((a + b) / 2) for a, b in zip(lo, hi)], name=name, **kw)


# Sketch planes. XY: (u, v) = (x, y), normal +z. XZ: (u, v) = (x, -z), normal +y.
# YZ: (u, v) = (y, z), normal +x.
def xz(x, z):
    return (x, -z)


# ------------------------------------------------------------------ cavity: n(z) stack
# The wall's inner face is a single-valued n(z), so the cavity is a stack of rectangles,
# straight or tapered at 45 deg. Each step: (name, z0, height, n at z0, taper deg).
tb = g.FBT - T
CAVITY = [
    ("Cavity rear band", -1.0, 51.0, g.MBT, 0),                  # small rect, runs up inside the plain cavity
    ("Cavity rear taper", g.MBH, g.MBT_Z - g.MBH, g.MBT, 45),     # 45 deg step out to the plain wall
    ("Cavity plain", g.MBT_Z, g.ZFB - tb - g.MBT_Z, T, 0),
    ("Cavity band taper", g.ZFB - tb, tb, T, -45),               # 45 deg step in to the front band
    ("Cavity front band", 60.0, g.ROOF_LOW - 60.0, g.FBT, 0),
    ("Cavity groove roof", g.ROOF_LOW, g.ZG0 - g.ROOF_LOW, g.FBT, 45),
    ("Cavity groove", g.ZG0, g.ZL0 - g.ZG0, g.GBS, 0),
    ("Cavity aperture", 60.0, ZT + 1 - 60.0, g.N_LIP, 0),
]


def n_inner(z):
    """Inner-face n at height z (matches wall_profile)."""
    if z < g.MBH:
        return g.MBT
    if z < g.MBT_Z:
        return g.MBT - (z - g.MBH)
    if z < g.ZFB - tb:
        return T
    if z < g.ZFB:
        return T + (z - (g.ZFB - tb))
    if z < g.ROOF_LOW:
        return g.FBT
    if z < g.ZG0:
        return g.FBT - (z - g.ROOF_LOW)
    if z < g.ZL0:
        return g.GBS
    return g.N_LIP


def frame_volume():
    """Frame volume before magnets etc: outer box minus the cavity stack, minus the capillary ring."""
    breaks = sorted({0, g.MBH, g.MBT_Z, g.ZFB - tb, g.ZFB, g.ROOF_LOW, g.ZG0, g.ZL0, ZT})
    v = 0.0
    for a, b in zip(breaks, breaks[1:]):
        def area(z):
            n = n_inner(z)
            return 4 * xo * yo - 4 * (xo - n) * (yo - n)
        e = 1e-9
        v += (b - a) / 6 * (area(a + e) + 4 * area((a + b) / 2) + area(b - e))  # Simpson: exact for quadratics
    ring = 4 * ((xo - g.CB0) * (yo - g.CB0) - (xo - g.CB1) * (yo - g.CB1))
    return v - ring * g.CB_D


# ------------------------------------------------------------------ magnets
MAG_POCKETS = []   # (cx, cy, along) along = 'x' or 'y'
for (mx, my, o) in g.MAGNETS:
    MAG_POCKETS.append((mx, my, "x" if o == "h" else "y"))


def pocket_rect(cx, cy, along, L, W):
    return rect_pts(L / 2, W / 2, cx, cy) if along == "x" else rect_pts(W / 2, L / 2, cx, cy)


# ------------------------------------------------------------------ rails
def rail_xy(xc):
    """Dovetail rail plus stop wings, (x, y) section; embedded 1 mm in the floor."""
    y = lambda n: -yo + n
    h_top = T + g.RAIL_H
    w0, w1 = g.RW0 / 2, g.RW1 / 2
    sw = STOP_W / 2
    return [(xc - w0, y(T - 1)), (xc + w0, y(T - 1)), (xc + w0, y(T)), (xc + w1, y(h_top)),
            (xc + sw, y(h_top)), (xc + sw, y(h_top + g.RS_H)), (xc - sw, y(h_top + g.RS_H)),
            (xc - sw, y(h_top)), (xc - w1, y(h_top)), (xc - w0, y(T))]


STOP_W = P["rail_stop_width"]


def rail_nz():
    """(y, z) section in the YZ plane: rail_section() with both floor ends sunk 1 mm into the wall
    (the stop chamfer continued at 45 deg)."""
    sec = g.rail_section()
    zl = sec[-1][1]
    pts = [(T - 1, sec[0][1])] + sec[1:-1] + [(T - 1, zl + 1)]
    return [(-yo + n, z) for n, z in pts]


# ------------------------------------------------------------------ grip
def grip_bump_nz():
    b = g.grip_bump()   # (T, a), (GB, b), (GB, tip), (T, c): extend the 45 deg flanks 1 mm into the wall
    (n0, z0), p1, p2, (n3, z3) = b
    return [(n0 - 1, z0 - 1), p1, p2, (n3 - 1, z3 + 1)]


def grip_pocket_nz():
    return g.grip_pocket()


GRIP_Y0 = g.GY - g.GL / 2
GRIP_Y1 = g.GY + g.GL / 2
BUMP_END = 2.0   # bump closes the pocket ends with 2 mm


# ------------------------------------------------------------------ build
def build():
    # parameters, for reference in the app (the script is the parametric source)
    for k in ("interior_width", "interior_height", "interior_depth", "wall"):
        c("parameters.add", name=k, expression=f"{P[k]} mm")

    # 1. frame block and cavity
    box("Frame block", (-xo, -yo, 0), (xo, yo, ZT), body_name="Frame")
    for name, z0, h, n, taper in CAVITY:
        poly("XY", z0, rect_pts(xo - n, yo - n), name + " sketch")
        kw = dict(distance=r(h), operation="cut", targets=["Frame"], name=name)
        if taper:
            kw["taper"] = taper
        c("solid.extrude", **kw)

    # capillary break: ring in the lip back face
    c("sketch.create", plane="XY", offset=r(g.ZL0), name="Capillary break sketch")
    c("sketch.line", points=[[r(u), r(v)] for u, v in rect_pts(xo - g.CB0, yo - g.CB0)], closed=True)
    c("sketch.line", points=[[r(u), r(v)] for u, v in rect_pts(xo - g.CB1, yo - g.CB1)], closed=True)
    c("sketch.finish")
    c("solid.extrude", distance=r(g.CB_D), operation="cut", targets=["Frame"], name="Capillary break")

    STAGES["frame"] = len(cmds)
    # 2. local magnet bosses on the wall end, then the pockets in the contact face (z = 0)
    B, L = g.BST, g.BSL
    boss = [(T - 1, 0), (B, 0), (B, g.MBH), (T - 1, g.BST_Z + 1)]
    for i, (cx, cy, al) in enumerate(MAG_POCKETS, 1):
        nm = f"Magnet boss {i}"
        if al == "x":
            poly("YZ", cx - L / 2, [(yo - n, z) for n, z in boss], nm + " sketch")
        else:
            sx = 1 if cx > 0 else -1
            poly("XZ", cy - L / 2, [xz(sx * (xo - n), z) for n, z in boss], nm + " sketch")
        c("solid.extrude", distance=r(L), operation="join", targets=["Frame"], name=nm)
    c("sketch.create", plane="XY", offset=-1, name="Magnet pockets sketch")
    for cx, cy, al in MAG_POCKETS:
        c("sketch.line", points=[[r(u), r(v)] for u, v in pocket_rect(cx, cy, al, g.PL, g.PW)], closed=True)
    c("sketch.finish")
    c("solid.extrude", distance=r(g.PD + 1), operation="cut", targets=["Frame"], name="Magnet pockets")

    STAGES["magnets"] = len(cmds)
    # 3. finger pulls on both side walls, top half (bump joined, then the 45 deg pocket cut)
    for side, sx in (("left", -1), ("right", 1)):
        X = lambda n: sx * (xo - n)
        poly("XZ", GRIP_Y0 - BUMP_END, [xz(X(n), z) for n, z in grip_bump_nz()], f"Grip bump {side} sketch")
        c("solid.extrude", distance=r(g.GL + 2 * BUMP_END), operation="join", targets=["Frame"],
          name=f"Grip bump {side}")
        poly("XZ", GRIP_Y0, [xz(X(n), z) for n, z in grip_pocket_nz()], f"Grip pocket {side} sketch")
        c("solid.extrude", distance=r(g.GL), operation="cut", targets=["Frame"], name=f"Grip pocket {side}")

    STAGES["grips"] = len(cmds)
    # 4. basket rails with end stops on the floor (x = -RX, +RX)
    for side, xc in (("L", -g.RX), ("R", g.RX)):
        rb = f"Rail {side}"
        poly("XY", g.RAIL_Z0, rail_xy(xc), f"Rail {side} plan sketch")
        c("solid.extrude", distance=r(g.RAIL_END + 1 - g.RAIL_Z0), operation="new", body_name=rb,
          name=f"Rail {side} plan")
        poly("YZ", xc - 10, rail_nz(), f"Rail {side} section sketch")
        c("solid.extrude", distance=20, operation="intersect", targets=[rb], name=f"Rail {side} section")
        c("solid.combine", target="Frame", tools=[rb], operation="join", name=f"Rail {side} join")

    STAGES["rails"] = len(cmds)
    # 5. split into four corners: Frame keeps +x / +y each time
    c("solid.split_body", body="Frame", plane="YZ", body_name="Left half", name="Split at x=0")
    c("solid.split_body", body="Frame", plane="XZ", body_name="Corner BR", name="Split right at y=0")
    c("solid.split_body", body="Left half", plane="XZ", body_name="Corner BL", name="Split left at y=0")
    c("body.rename", body="Frame", name="Corner TR")
    c("body.rename", body="Left half", name="Corner TL")

    STAGES["split"] = len(cmds)
    # 6. seam tongue and groove. TL and BR carry tongues on both seams, TR and BL grooves.
    tg, td, tz = g.TG, g.TD, g.TZ_END
    gw, gd = SEAM_CLEAR_W, SEAM_CLEAR_D
    nt0, nt1 = T / 2 - tg / 2, T / 2 + tg / 2                 # tongue across the wall (n)
    ng0, ng1 = nt0 - gw / 2, nt1 + gw / 2                      # groove: width clearance split each side

    def seam_pts(s, depth, z_end):
        """(across, z) outline. across runs from the seam face (0) into the mating part (s = +1/-1);
        the outline starts 1 mm back inside the carrier. The far end is chamfered 45 deg so the
        tongue prints face-down without an overhang."""
        return [(-s * 1.0, -1.0), (s * depth, -1.0), (s * depth, z_end - depth), (0.0, z_end), (-s * 1.0, z_end)]

    seams = [
        # (wall, carrier, receiver, s): s = direction from the carrier into the receiver
        ("top", "Corner TL", "Corner TR", +1),
        ("bottom", "Corner BR", "Corner BL", -1),
        ("left", "Corner TL", "Corner BL", -1),
        ("right", "Corner BR", "Corner TR", +1),
    ]
    for wall, carrier, receiver, s in seams:
        for kind, body, depth, z_end, n0, n1, op in (
                ("tongue", carrier, td, tz, nt0, nt1, "join"),
                ("groove", receiver, td + gd, tz + gd, ng0, ng1, "cut")):
            pts = seam_pts(s, depth, z_end)
            if kind == "tongue":
                pts = [(a, max(z, 0.0)) for a, z in pts]      # the tongue starts at the contact face
            nm = f"Seam {kind} {wall}"
            if wall in ("top", "bottom"):
                sy = 1 if wall == "top" else -1
                y_lo = min(sy * (yo - n1), sy * (yo - n0))
                poly("XZ", y_lo, [xz(a, z) for a, z in pts], nm + " sketch")
            else:
                sx = 1 if wall == "right" else -1
                x_lo = min(sx * (xo - n1), sx * (xo - n0))
                poly("YZ", x_lo, pts, nm + " sketch")
            c("solid.extrude", distance=r(n1 - n0), operation=op, targets=[body], name=nm)
        STAGES[f"seam {wall}"] = len(cmds)

    # 7. bought and reference parts placed in the assembly
    box("Window", (-g.WIN_W / 2, -g.WIN_H / 2, g.ZW0), (g.WIN_W / 2, g.WIN_H / 2, g.ZW1), body_name="Window")
    mags = []
    for i, (cx, cy, al) in enumerate(MAG_POCKETS, 1):
        lo = (cx - g.ML / 2, cy - g.MW / 2) if al == "x" else (cx - g.MW / 2, cy - g.ML / 2)
        hi = (cx + g.ML / 2, cy + g.MW / 2) if al == "x" else (cx + g.MW / 2, cy + g.ML / 2)
        nm = f"Magnet wall {i:02d}"
        box(nm, (lo[0], lo[1], g.MR), (hi[0], hi[1], g.MR + g.MH), body_name=nm, operation="new")
        mags.append(nm)

    STAGES["window+magnets"] = len(cmds)
    # 8. basket
    BY0, BY1 = g.BY0, g.BY1
    bx = g.BL / 2
    box("Basket block", (-bx, BY0, g.BZ0), (bx, BY1, g.BZ0 + g.BD), body_name="Basket", operation="new")
    box("Basket hollow", (-bx + g.BW, BY0 + g.BB, g.BZ0 + g.BW), (bx - g.BW, BY1 + 1, g.BZ0 + g.BD - g.BW),
        operation="cut", targets=["Basket"])
    yc = -yo + T + g.RAIL_H                   # slot ceiling = rail top
    slope = (g.RW1 - g.RW0) / 2 / g.RAIL_H    # half-width change per mm of height
    hw_ceil = g.RW1 / 2 + g.RC
    hw_under = hw_ceil - slope * g.SD
    hw_low = hw_under - slope * 1.0
    for side, xc in (("L", -g.RX), ("R", g.RX)):
        poly("XY", g.BZ0 - 1, [(xc - hw_low, BY0 - 1), (xc + hw_low, BY0 - 1), (xc + hw_ceil, yc), (xc - hw_ceil, yc)],
             f"Basket slot {side} sketch")
        c("solid.extrude", distance=r(g.BD + 2), operation="cut", targets=["Basket"], name=f"Basket slot {side}")

    # 8b. legs, separate parts glued under the bottom wall
    for side, xc in (("L", -g.LEG_X), ("R", g.LEG_X)):
        box(f"Leg {side}", (xc - g.LEG_L / 2, -yo - g.LEG_H, g.LEG_Z0), (xc + g.LEG_L / 2, -yo, g.LEG_Z0 + g.LEG_D),
            body_name=f"Leg {side}", operation="new")
        c("solid.fillet", edges=[[r(xc), r(-yo - g.LEG_H), r(g.LEG_Z0 + g.LEG_D)]], radius=r(g.LEG_R),
          name=f"Leg {side} rolling edge")

    STAGES["basket"] = len(cmds)
    # 9. magnet test coupon: a wall stub with 1 pocket, pull hole through the wall
    cx0, cy0 = COUPON_AT
    L, H = COUPON_L, COUPON_H
    box("Coupon block", (cx0 - L / 2, cy0, 0), (cx0 + L / 2, cy0 + g.BST, H), body_name="Coupon", operation="new")
    c("sketch.create", plane="XY", offset=-1, name="Coupon pockets sketch")
    for dx in (0.0,):
        c("sketch.line", points=[[r(u), r(v)] for u, v in pocket_rect(cx0 + dx, cy0 + g.N_MAG, "x", g.PL, g.PW)],
          closed=True)
    c("sketch.finish")
    c("solid.extrude", distance=r(g.PD + 1), operation="cut", targets=["Coupon"], name="Coupon pockets")
    c("solid.cylinder", diameter=COUPON_HOLE, height=r(g.BST + 2), base=[r(cx0), r(cy0 - 1), r(H - 6)],
      axis=[0, 1, 0], operation="cut", targets=["Coupon"], name="Coupon pull hole")
    STAGES["coupon"] = len(cmds)
    return mags


SEAM_CLEAR_W = 0.2   # groove wider than the tongue (total, across the wall)
SEAM_CLEAR_D = 0.3   # groove deeper and longer than the tongue
STAGES = {}
COUPON_AT = (220.0, -150.0)
COUPON_L, COUPON_H, COUPON_HOLE = 36.0, 18.0, 5.0

PRINTED = {
    # body: (stl name, point on its print face)
    "Corner TL": ("corner_TL_grip_tongues", (-xo + 4.5, 100.0, ZT)),
    "Corner TR": ("corner_TR_grip_grooves", (xo - 4.5, 100.0, ZT)),
    "Corner BL": ("corner_BL_rail_grooves", (-xo + 4.5, -100.0, ZT)),
    "Corner BR": ("corner_BR_rail_tongues", (xo - 4.5, -100.0, ZT)),
    "Basket": ("basket", (0.0, g.BY0, g.BZ0 + g.BD / 2)),
    "Coupon": ("magnet_coupon", (COUPON_AT[0] + COUPON_L / 2 - 2, COUPON_AT[1] + g.BST / 2, COUPON_H)),
    "Leg L": ("leg", (-g.LEG_X - g.LEG_L / 2, -yo - g.LEG_H / 2, g.LEG_Z0 + g.LEG_D / 2)),   # print 2; Leg R is identical
}


# ------------------------------------------------------------------ assembly structure, looks, metadata
REPO = "github.com/justinberi/pco_filament_cover"
PETG_C, ACRYL_C, MAG_C = "#f26a21", "#9fd3ea", "#8c939b"


def structure(mags):
    c("material.create", name="PETG", density_g_cm3=P["petg_density"])
    c("material.create", name="Cast acrylic (PMMA)", density_g_cm3=P["acrylic_density"])
    c("material.create", name="NdFeB", density_g_cm3=P["magnet_density"])

    c("component.create", name="Cover", parent="root", activate=False)            # first: grounded
    c("component.create", name="Basket assembly", parent="root", activate=False)
    c("component.create", name="Test pieces", parent="root", activate=False)

    corners = {
        "Corner TL": "Top-left corner: finger pull, tongues on both seams",
        "Corner TR": "Top-right corner: finger pull, grooves on both seams",
        "Corner BL": "Bottom-left corner: basket rail + stop, grooves on both seams",
        "Corner BR": "Bottom-right corner: basket rail + stop, tongues on both seams",
    }
    parts = []   # (component, parent, bodies, metadata)
    for nm, desc in corners.items():
        stl = PRINTED[nm][0]
        parts.append((nm, "Cover", [nm], dict(
            part_number=f"PCO-FC-{nm[-2:]}", description=desc, bom_type="normal", material="PETG",
            properties={"process": "FDM, front face down, no supports", "stl": f"cad/stl/{stl}.stl"})))
    parts.append(("Window", "Cover", ["Window"], dict(
        part_number="PCO-FC-WIN", bom_type="purchased", material="cast acrylic",
        description=f"Cast acrylic sheet {g.WIN_W:g} x {g.WIN_H:g} x {g.WT:g} mm, clear, cut to size",
        properties={"source": "any plastics cutter (cut-to-size)", "tolerance": "+/-1 mm cut, 2.7-3.3 thick OK"})))
    mag_meta = dict(part_number="19x7x1.5 block", bom_type="purchased", material="NdFeB",
                    description="Block magnet 19 x 7 x 1.5 mm, magnetised through the 1.5 mm side (on hand)",
                    properties={"model": "modelled from the owner's dimensions"})
    for m in mags:
        parts.append((m.replace("Magnet wall", "Wall magnet"), "Cover", [m], mag_meta))
    for side, word in (("L", "left"), ("R", "right")):
        parts.append((f"Leg {word}", "Cover", [f"Leg {side}"], dict(
            part_number="PCO-FC-LEG", bom_type="normal", material="PETG",
            description=f"Leg {g.LEG_L:g} x {g.LEG_D:g} x {g.LEG_H:g} mm, front edge R{g.LEG_R:g}, glued under the bottom wall",
            properties={"process": "FDM, on its end, print 2, no supports", "stl": "cad/stl/leg.stl"})))
    parts.append(("Basket", "Basket assembly", ["Basket"], dict(
        part_number="PCO-FC-BSK", bom_type="normal", material="PETG",
        description=f"Desiccant basket {g.BL:g} x {g.BD:g} x {g.BH:g} mm, dovetail slots",
        properties={"process": "FDM, underside down, no supports", "stl": "cad/stl/basket.stl"})))
    parts.append(("Magnet test coupon", "Test pieces", ["Coupon"], dict(
        part_number="PCO-FC-CPN", bom_type="normal", material="PETG",
        description="Wall stub with 1 magnet pocket: check the magnet fits flush, before the big parts",
        properties={"process": "FDM, print 1", "stl": "cad/stl/magnet_coupon.stl"})))

    for comp, parent, bodies, meta in parts:
        c("component.create", name=comp, parent=parent, activate=False)
        c("component.move_bodies", component=comp, bodies=bodies)
        c("component.metadata.set", component=comp, **meta)

    c("component.metadata.set", component="Cover", part_number="PCO-FC-100", bom_type="normal",
      description="Magnetic side cover: 4 glued PETG corners, acrylic window, 6 magnets, 2 glued-on legs")
    c("component.metadata.set", component="Basket assembly", part_number="PCO-FC-200", bom_type="normal",
      description="Desiccant basket; slides on the floor rails to the stops")
    c("component.metadata.set", component="Test pieces", part_number="PCO-FC-900", bom_type="normal",
      description="Print-first test pieces (not part of the cover)")
    c("document.metadata.set", values={
        "project": "Prusa CORE One magnetic filament side cover", "part_number": "PCO-FC", "revision": "v3",
        "description": f"Generated by tools/build_cad.py from design/parameters.json ({REPO}). "
                       "Edits made in the app are lost on the next rebuild: change parameters.json instead.",
        "license": "see LICENSE"})

    printed = [b for b in PRINTED] + ["Leg R"]
    c("material.assign", bodies=printed, material="PETG")
    c("material.assign", bodies=["Window"], material="Cast acrylic (PMMA)")
    c("material.assign", bodies=mags, material="NdFeB")
    c("appearance.assign", bodies=[b for b in printed if b != "Basket"], color=PETG_C)
    c("appearance.assign", bodies=["Basket"], color="#c4500f")
    c("appearance.assign", bodies=["Window"], color=ACRYL_C, opacity=0.3)
    c("appearance.assign", bodies=mags, color=MAG_C)

    cover_occ = ["Cover:1"] + [f"{comp}:1" for comp, parent, _, _ in parts if parent == "Cover"] + \
                ["Test pieces:1", "Magnet test coupon:1"]
    c("joint.rigid_group", occurrences=cover_occ, name="Cover (rigid)")
    c("joint.rigid_group", occurrences=["Basket assembly:1"] +
      [f"{comp}:1" for comp, parent, _, _ in parts if parent == "Basket assembly"], name="Basket (rigid)")
    o = [0, r(g.BY0), r(g.BZ0 + g.BD)]
    c("joint.create", type="slider", name="Basket slide", flip=True, limits=[[-r(g.BZ0 + g.BD), 0]],
      a={"occurrence": "Cover:1", "point": o, "z": [0, 0, 1]},
      b={"occurrence": "Basket assembly:1", "point": o, "z": [0, 0, 1]})

    for body, (stl, pt) in PRINTED.items():
        c("body.print_face", body=body, point=[r(v) for v in pt])


def exports():
    for body, (stl, _) in PRINTED.items():
        c("file.export", path=f"cad/stl/{stl}.stl", bodies=[body], lay_on_print_faces=True, chord=0.02)
    c("file.export", path="cad/pco_filament_cover.step")


SLIDE_OUT = -(g.BZ0 + g.BD)
CHECKS = [   # run on the saved design by tools/make_cad.sh; tools/check_model.py reads the results by index
    {"command": "joint.list", "params": {"summary": True, "moving_only": True, "dof_free_only": True}},
    {"command": "body.print_faces", "params": {"bodies": list(PRINTED)}},
    {"command": "inspect.interference", "params": {"budget_s": 600}},
    {"command": "joint.drive", "params": {"joint": "Basket slide", "value": SLIDE_OUT}},
    {"command": "inspect.measure", "params": {"bodies": ["Basket"]}},
    {"command": "joint.drive", "params": {"joint": "Basket slide", "value": 0}},
    {"command": "inspect.measure", "params": {}},
    {"command": "motion.study", "params": {"name": "Basket out and back", "steps": 40,
                                           "keys": [{"joint": "Basket slide",
                                                     "points": [[0, 0], [20, SLIDE_OUT], [40, 0]]}]}},
    {"command": "motion.interference", "params": {"study": "Basket out and back", "occurrences": ["Basket assembly:1"],
                                                  "against": ["Cover:1"], "budget_s": 600}},
    {"command": "assembly.mass_properties", "params": {}},
    {"command": "assembly.bom", "params": {"levels": "flat", "mass": True, "path": "cad/bom_from_model.csv"}},
]


def expected():
    return {
        "frame_shell_mm3": r(frame_volume()),
        "magnet_bosses_mm3": r(len(MAG_POCKETS) * g.BSL * (g.poly_area(g.magnet_boss()) - g.poly_area(
            [(T, 0), (g.MBT, 0), (g.MBT, g.MBH), (T, g.MBT_Z)]))),
        "magnet_pockets_mm3": r(len(MAG_POCKETS) * g.PL * g.PW * g.PD),
        "grip_bump_area_mm2": r(g.poly_area(g.grip_bump())),
        "rail_section_area_mm2": r(g.poly_area(g.rail_section())),
        "outside": [2 * xo, 2 * yo, ZT],
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mags = build()
    structure(mags)
    STAGES["structure"] = len(cmds)
    exports()
    script = {"commands": cmds}
    (OUT / "cover.json").write_text(json.dumps(script, indent=1) + "\n")
    (OUT / "checks.json").write_text(json.dumps({"commands": CHECKS}, indent=1) + "\n")
    meta = {"printed": PRINTED, "magnets": mags, "expected": expected(), "stages": STAGES}
    for label, n in STAGES.items():   # truncated scripts for stage checks
        (OUT / "stages").mkdir(exist_ok=True)
        (OUT / "stages" / f"{n:04d}_{label.replace(' ', '_').replace('+', '_')}.json").write_text(
            json.dumps({"commands": cmds[:n]}) + "\n")
    (OUT / "build_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(f"{len(cmds)} commands -> {OUT / 'cover.json'}")
    print(json.dumps(meta["expected"], indent=1))


if __name__ == "__main__":
    main()
