#!/usr/bin/env python3
"""Pass/fail on the SolidCraft check run (cad/model_checks.json, from cad/build/checks.json).

Compares each body's volume with the hand-calculated figures in cad/build/build_meta.json,
and checks joints, interference, print faces, materials and the basket slide. Exits 1 on a failure.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_concepts as g  # noqa: E402

res = json.loads((ROOT / "cad" / "model_checks.json").read_text())
meta = json.loads((ROOT / "cad" / "build" / "build_meta.json").read_text())
out = []


def chk(name, ok, value=""):
    out.append({"check": name, "ok": bool(ok), "value": value})


jl, pf, inter, _, out_meas, _, meas, _, motion, mass, bom = res
chk("joints: no conflicts, nothing floating", not jl["conflicts"] and not jl["floating"])
moving = [d for d in jl["dof"] if d["dof"]]
chk("only the basket group moves, 1 dof", all(d["dof"] == 1 for d in moving) and len(moving) == 2, len(moving))
chk("every printed body has a print face", all(b["status"] == "set" for b in pf["bodies"]))
chk("no interference at home", inter["count"] == 0 and not inter["unchecked"], inter["count"])
bb = out_meas["bodies"][0]["bbox"]
chk("basket slides fully out (front at z = 0)", abs(bb["max"][2]) < 1e-6, bb["max"][2])
chk("basket slide clear over the whole travel", motion["clear"], len(motion["collisions"]))
bodies = {b["name"]: b for b in meas["bodies"]}
default = [n for n, b in bodies.items() if b.get("material", "Default") == "Default"]
chk("no body left on Default material", not default, default)

# hand-calculated volumes (tools/build_cad.py, stage by stage)
tongue = (g.TD * (g.TZ_END - g.TD) + g.TD ** 2 / 2) * g.TG
gd = g.TD + 0.3
groove = (gd * (g.TZ_END + 0.3 - gd) + gd ** 2 / 2) * (g.TG + 0.2)
exp_basket = (g.BL * g.BH * g.BD - (g.BL - 2 * g.BW) * (g.BH - g.BB) * (g.BD - 2 * g.BW)
              - 2 * ((g.RW1 - 2 * (g.RW1 - g.RW0) / 2 / g.RAIL_H * g.SD + 2 * g.RC) / 2
                     + (g.RW1 + 2 * g.RC) / 2) * g.SD * g.BD)
chk("basket volume matches hand calc", abs(bodies["Basket"]["volume_mm3"] - exp_basket) < 1, round(exp_basket, 1))
corners = sum(bodies[f"Corner {k}"]["volume_mm3"] for k in ("TL", "TR", "BL", "BR"))
seams = 4 * tongue - 4 * groove
frame = meta["expected"]["frame_shell_mm3"] + meta["expected"]["magnet_bosses_mm3"] - meta["expected"]["magnet_pockets_mm3"]
chk("tongues add / grooves remove the hand-calc volume",
    abs((bodies["Corner TL"]["volume_mm3"] - bodies["Corner TR"]["volume_mm3"]) - (2 * tongue + 2 * groove)) < 0.5)


def rail_volume(step=0.05):
    """Rail + stop above the floor: rail_section() swept across its dovetail / stop width (numeric)."""
    import build_cad as b
    sec, v = g.rail_section(), 0.0
    n = g.T + step / 2
    while n < g.T + g.RAIL_H + g.RS_H:
        h = n - g.T
        w = g.RW0 + (g.RW1 - g.RW0) * h / g.RAIL_H if h <= g.RAIL_H else b.STOP_W
        z = g.RAIL_Z0 + step / 2
        while z < g.RAIL_END:
            v += w * step * step if g._inside((n, z), sec) else 0.0
            z += step
        n += step
    return v


grips = 2 * (g.poly_area(g.grip_bump()) * (g.GL + 4) - g.GH * g.GD * g.GL)
exp_corners = frame + seams + grips + 2 * rail_volume()
chk("corners = frame + finger pulls + rails + seams (within 0.1 %)",
    abs(corners - exp_corners) / exp_corners < 0.001, f"{corners:.0f} vs {exp_corners:.0f} mm3")
chk("window is the ordered sheet", abs(bodies["Window"]["volume_mm3"] - g.WIN_W * g.WIN_H * g.WT) < 1)
mags = [b for n, b in bodies.items() if n.startswith("Magnet")]
chk("6 magnets, 19 x 7 x 1.5", len(mags) == 6 and all(abs(b["volume_mm3"] - g.ML * g.MW * g.MH) < 0.01 for b in mags), len(mags))

legs = [bodies[f"Leg {k}"] for k in "LR"]
chk("legs reach the table, spool centre at the measured height",
    all(abs(g.SPY - b["bbox"]["min"][1] - g.HUB_H) < 1e-6 and abs(b["bbox"]["max"][1] + g.yo) < 1e-6 for b in legs), g.LEG_H)

import math  # noqa: E402
exp_leg = g.LEG_L * (g.LEG_D * g.LEG_H - g.LEG_R ** 2 * (1 - math.pi / 4))
chk("legs have the rounded front edge (volume)", all(abs(b["volume_mm3"] - exp_leg) < 1 for b in legs), round(exp_leg, 1))

kg = {gr["frame_occurrence"]: gr["mass"]["mass_kg"] for gr in mass["groups"] if gr.get("mass")}
petg = sum(r["mass_g"] for r in bom["rows"] if r["material"] == "PETG")
summary = {"checks": out, "petg_g_model": round(petg, 1),
           "group_mass_kg": {str(k): round(v, 3) for k, v in kg.items()}}
(ROOT / "cad" / "model_checks_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
for c in out:
    print(f"  [{'ok' if c['ok'] else 'FAIL'}] {c['check']}" + (f": {c['value']}" if c["value"] != "" else ""))
print(f"PETG in the model: {petg:.0f} g; group masses (kg): {summary['group_mass_kg']}")
if not all(c["ok"] for c in out):
    sys.exit(1)
