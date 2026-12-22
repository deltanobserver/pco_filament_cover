#!/usr/bin/env python3
"""Write the SolidCraft build script (cad/build/cover.json) for the v4 cover. Run tools/make_cad.sh."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry as g
P, XO, YO, T, ZT = g.P, g.XO, g.YO, g.T, g.ZT
OUT = g.ROOT / "cad" / "build"
cmds = []
def c(command, **params): cmds.append({"command": command, "params": params})
def r(v): return round(v, 4)
def poly(plane, offset, loops, name):
    c("sketch.create", plane=plane, offset=r(offset), name=name)
    for pts in loops: c("sketch.line", points=[[r(u), r(v)] for u, v in pts], closed=True)
    c("sketch.finish")
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def box(name, lo, hi, **kw):
    c("solid.box", length=r(hi[0]-lo[0]), width=r(hi[1]-lo[1]), height=r(hi[2]-lo[2]),
      center=[r((a+b)/2) for a, b in zip(lo, hi)], name=name, **kw)
def cut(name, lo, hi, body): box(name, lo, hi, operation="cut", targets=[body])
# Sketch planes: XY (x, y) +z; XZ (x, -z) +y; YZ (y, z) +x.
PANEL, CORNERS = "Prusa right side panel", ["Corner TL", "Corner TR", "Corner BL", "Corner BR"]

def build():
    F = "Frame"
    # frame: block, cavity, window ridge, aperture, capillary ring
    box("Frame block", (-XO, -YO, 0), (XO, YO, ZT), body_name=F)
    cut("Cavity", (-XO+T, -YO+T, -1), (XO-T, YO-T, g.ZW1), F)
    ax, ay = XO-P["rim"], YO-P["rim"]
    cut("Aperture", (-ax, -ay, g.ZW1-1), (ax, ay, ZT+1), F)
    n0, n1 = P["capillary_n"], P["capillary_n"]+P["capillary_w"]
    poly("XY", g.ZW1, [rect(-XO+n0, -YO+n0, XO-n0, YO-n0), rect(-XO+n1, -YO+n1, XO-n1, YO-n1)], "Capillary break sketch")
    c("solid.extrude", distance=P["capillary_d"], operation="cut", targets=[F], name="Capillary break")
    # rounded corners: outside, inside (concentric, so the wall keeps its thickness) and window opening
    four = lambda x, y, z: [[r(i*x), r(j*y), r(z)] for i in (-1, 1) for j in (-1, 1)]
    c("solid.fillet", edges=four(XO, YO, ZT/2), radius=P["corner_r"], name="Outside corners")
    c("solid.fillet", edges=four(XO-T, YO-T, g.ZW1/2), radius=P["corner_r"]-T, name="Inside corners")
    c("solid.fillet", edges=four(ax, ay, (g.ZW1+ZT)/2), radius=P["aperture_r"], name="Opening corners")
    # disc pockets, open to the steel
    for i, (dx, dy) in enumerate(g.DISCS, 1):
        c("solid.cylinder", diameter=r(2*g.DR), height=r(g.DD+1), base=[r(dx), r(dy), -1], axis=[0, 0, 1], operation="cut", targets=[F], name=f"Disc pocket {i}")
    # hand-hold nubs: flat hook face toward the printer, 45 deg face toward the front, sloped ends
    o, z0, tip, ch, L = P["nub_out"], P["nub_z0"], P["nub_tip"], P["nub_chamfer"], P["nub_len"]
    for s, w in ((-1, "left"), (1, "right")):
        nb = f"Nub {w}"
        sec = [(1, z0), (-o+ch, z0), (-o, z0+ch), (-o, z0+tip), (1, z0+tip+o+1)]
        poly("XZ", P["nub_y"]-L/2, [[(s*(XO-n), -z) for n, z in sec]], nb+" section")
        c("solid.extrude", distance=L, operation="new", body_name=nb, name=nb)
        y0, y1, e = P["nub_y"]-L/2, P["nub_y"]+L/2, P["nub_end_slope"]
        poly("XY", 0, [[(s*(XO-1), y0), (s*XO, y0), (s*(XO+o), y0+e), (s*(XO+o), y1-e), (s*XO, y1), (s*(XO-1), y1)]], nb+" plan")
        c("solid.extrude", distance=ZT, operation="intersect", targets=[nb], name=nb+" ends")
        c("solid.combine", target=F, tools=[nb], operation="join", name=nb+" join")
    # four corners
    c("solid.split_body", body=F, plane="YZ", body_name="Left half", name="Split at x=0")
    c("solid.split_body", body=F, plane="XZ", body_name="Corner BR", name="Split right at y=0")
    c("solid.split_body", body="Left half", plane="XZ", body_name="Corner BL", name="Split left at y=0")
    c("body.rename", body=F, name="Corner TR"); c("body.rename", body="Left half", name="Corner TL")
    # glued half laps, full depth: TL and BR carry the outer tabs, TR and BL are relieved
    l, t, gp, ge = P["lap_len"], P["lap_t"], P["lap_gap"], P["lap_end_gap"]
    for w, car, rec in (("top", "Corner TL", "Corner TR"), ("bottom", "Corner BR", "Corner BL"),
                        ("left", "Corner TL", "Corner BL"), ("right", "Corner BR", "Corner TR")):
        def ext(u0, u1, n0, n1, za, zb):
            d = {"top": 1, "bottom": -1, "left": -1, "right": 1}[w]
            u = sorted((d*u0, d*u1))
            if w in ("top", "bottom"):
                v = sorted((k*(YO-n) for n in (n0, n1) for k in [1 if w == "top" else -1])); return (u[0], v[0], za), (u[1], v[1], zb)
            v = sorted((k*(XO-n) for n in (n0, n1) for k in [1 if w == "right" else -1])); return (v[0], u[0], za), (v[1], u[1], zb)
        cut(f"Lap relief {w}", *ext(-1, l+ge, -1, t+gp, -1, ZT+1), rec)
        box(f"Lap tab {w}", *ext(-1, l, 0, t, 0, ZT), operation="join", targets=[car])
    # window, magnets
    box("Window", (-g.WX, -g.WY, g.ZW0), (g.WX, g.WY, g.ZW1), body_name="Window", operation="new")
    mags = []
    for i, (dx, dy) in enumerate(g.DISCS, 1):
        mags.append(f"Disc {i}")
        c("solid.cylinder", diameter=P["disc"][0], height=P["disc"][1], base=[r(dx), r(dy), 0], axis=[0, 0, 1], operation="new", body_name=mags[-1], name=mags[-1])
    # two baskets, plain open-topped boxes
    z0, z1 = P["basket_z"]; w, fl = P["basket_wall"], P["basket_floor"]; y0 = g.FLOOR
    for s, n in ((-1, "Basket L"), (1, "Basket R")):
        a, b = sorted((s*g.BX0, s*g.BX1))
        box(n+" block", (a, y0, z0), (b, g.BTOP, z1), body_name=n, operation="new")
        cut(n+" hollow", (a+w, y0+fl, z0+w), (b-w, g.BTOP+1, z1-w), n)
    cx = 230
    # slide test bar: 4 discs and a diamond hole for hanging a weight
    cy = -100
    box("Test bar block", (cx-32, cy, 0), (cx+32, cy+T, 18), body_name="Disc test bar", operation="new")
    for i, dx in enumerate((-24, -8, 8, 24), 1):
        c("solid.cylinder", diameter=r(2*g.DR), height=r(g.DD+1), base=[cx+dx, cy+T/2, -1], axis=[0, 0, 1], operation="cut", targets=["Disc test bar"], name=f"Test bar pocket {i}")
    poly("XZ", cy-1, [[(cx-3.5, -10), (cx, -6.5), (cx+3.5, -10), (cx, -13.5)]], "Test bar hole sketch")
    c("solid.extrude", distance=T+2, operation="cut", targets=["Disc test bar"], name="Test bar hole")
    return mags

PRINT = {"Corner TL": ("corner_TL", (-XO+8, 100, ZT)), "Corner TR": ("corner_TR", (XO-8, 100, ZT)),
         "Corner BL": ("corner_BL", (-XO+8, -100, ZT)), "Corner BR": ("corner_BR", (XO-8, -100, ZT)),
         "Basket L": ("basket", (-(g.BX0+g.BX1)/2, g.FLOOR, 17)), "Disc test bar": ("disc_test_bar", (230, -95, 18))}

STEP = "cad/reference/prusa-core-one-side-panels.step"       # not in git: see cad/reference/SOURCES.md
def structure(mags, ref):
    for n, d in (("PETG", P["petg_density"]), ("Cast acrylic (PMMA)", P["acrylic_density"]), ("NdFeB", P["magnet_density"])):
        c("material.create", name=n, density_g_cm3=d)
    for n in ("Cover", "Test pieces"): c("component.create", name=n, parent="root", activate=False)
    parts = [(n, "Cover", n, "PETG", "normal", f"PCO-FC-{n[-2:]}", "Frame corner, glued half laps" + (", hand hold" if n[-2] == "T" else "")) for n in CORNERS]
    parts += [("Window sheet", "Cover", "Window", "Cast acrylic (PMMA)", "purchased", "PCO-FC-WIN", f"3 mm clear cast acrylic, {P['window_w']} x {P['window_h']} mm, cut from A3")]
    parts += [(m+" (8x3)", "Cover", m, "NdFeB", "purchased", "8x3 disc", "Disc magnet 8 mm dia x 3 mm, rated 1.25 kg pull; modelled from the listing") for m in mags]
    parts += [("Desiccant basket L", "Cover", "Basket L", "PETG", "normal", "PCO-FC-BSK", "Desiccant basket, glued in after the window, same part both sides"),
              ("Desiccant basket R", "Cover", "Basket R", "PETG", "normal", "PCO-FC-BSK", "Desiccant basket, glued in after the window, same part both sides"),
              ("Disc slide test bar", "Test pieces", "Disc test bar", "PETG", "normal", "PCO-FC-BAR", "Holds 4 discs; hang a weight to measure the real grip")]
    for comp, par, body, mat, bt, pn, desc in parts:
        c("component.create", name=comp, parent=par, activate=False)
        c("component.move_bodies", component=comp, bodies=[body])
        c("component.metadata.set", component=comp, part_number=pn, description=desc, bom_type=bt, material=mat)
        c("material.assign", bodies=[body], material=mat)
    for n, pn, d in (("Cover", "PCO-FC-100", "Spool cover: glued frame, window, magnets"), ("Test pieces", "PCO-FC-900", "Not part of the cover")):
        c("component.metadata.set", component=n, part_number=pn, description=d, bom_type="normal")
    if not ref: return
    c("material.create", name="Reference (massless)", density_g_cm3=0.001)
    c("component.create", name="Printer (reference)", parent="root", activate=False)
    c("component.metadata.set", component="Printer (reference)", part_number="REF", description="Prusa CORE One right side panel, for reference only", bom_type="reference")
    # Prusa's panel: STEP (x, y, z) -> model (y - 0.30, z - 151.70, x - 206); body 0 is the right-hand panel
    c("component.activate", component="Printer (reference)")
    c("file.insert_step", path=STEP, name="Prusa side panel", link=False, flatten=True, body_index=0,
      matrix=[0, 1, 0, r(158.63-g.CX+0.005), 0, 0, 1, r(73.80-g.CZ), 1, 0, 0, -206.0])
    c("component.activate", component="root")

def finish(mags, panel):
    if panel:
        c("body.rename", body=panel, name=PANEL)
        c("material.assign", bodies=[PANEL], material="Reference (massless)")
        c("component.metadata.set", component="Prusa side panel", part_number="REF-PANEL", description="Prusa CORE One right side panel (Prusa Research, GPL-3.0)", bom_type="reference",
      properties={"source": "printables.com/model/1086498"})
    c("appearance.assign", bodies=CORNERS+["Disc test bar"], color="#f26a21")
    c("appearance.assign", bodies=["Basket L", "Basket R"], color="#c4500f"); c("appearance.assign", bodies=["Window"], color="#9fd3ea", opacity=0.25)
    c("appearance.assign", bodies=mags, color="#8c939b")
    if panel: c("appearance.assign", bodies=[PANEL], color="#2b2d30")
    kids = [n+":1" for n in CORNERS] + ["Window sheet:1"] + [m+" (8x3):1" for m in mags] + ["Desiccant basket L:1", "Desiccant basket R:1"]
    c("joint.rigid_group", occurrences=["Cover:1"]+kids+["Test pieces:1", "Disc slide test bar:1"] + (["Printer (reference):1", "Prusa side panel:1"] if panel else []), name="Cover (rigid)")
    c("document.metadata.set", values={"project": "Prusa CORE One spool cover", "part_number": "PCO-FC", "revision": "v4",
      "description": "Generated by tools/build_cad.py from design/parameters.json; edits made in the app are lost on rebuild."})
    for b, (_, pt) in PRINT.items(): c("body.print_face", body=b, point=[r(v) for v in pt])
    if panel: return                      # the panel-free build writes the files
    for b, (s, _) in PRINT.items(): c("file.export", path=f"cad/stl/{s}.stl", bodies=[b], lay_on_print_faces=True, chord=0.02)
    c("file.export_step", path="cad/pco_filament_cover.step", bodies=list(PRINT)+["Basket R", "Window"]+mags)

CHECKS = [("joint.list", {"summary": True, "moving_only": True, "dof_free_only": True}), ("body.print_faces", {"bodies": list(PRINT)}),
          ("inspect.interference", {"budget_s": 600}), ("inspect.measure", {}),
          ("assembly.bom", {"levels": "flat", "mass": True, "path": "cad/bom_from_model.csv"})]
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"with_panel.json").unlink(missing_ok=True)
    for name, ref in [("cover", False)] + ([("with_panel", True)] if (g.ROOT/STEP).exists() else []):
        cmds.clear(); m = build(); structure(m, ref)
        finish(m, "Sestava Box A2 v22: Bo\u010dnice prav\u00e1 zapu\u0161t\u011bn\u00e1 A8 v51" if ref else None)
        (OUT/f"{name}.json").write_text(json.dumps({"commands": cmds}, indent=1)+"\n"); print(name, len(cmds), "commands")
    (OUT/"checks.json").write_text(json.dumps({"commands": [{"command": a, "params": b} for a, b in CHECKS]}, indent=1)+"\n")
