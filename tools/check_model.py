#!/usr/bin/env python3
"""Pass/fail on the SolidCraft check run (cad/model_checks.json). Volumes are compared with hand calculations."""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry as g
P, ROOT, XO, YO, T = g.P, g.ROOT, g.XO, g.YO, g.T
jl, pf, inter, meas, bom = json.loads((ROOT/"cad"/"model_checks.json").read_text())
out = []
def chk(n, ok, v=""): out.append({"check": n, "ok": bool(ok), "value": v})
B = {b["name"]: b for b in meas["bodies"]}
chk("joints: no conflicts, nothing floating", not jl["conflicts"] and not jl["floating"])
chk("every printed body has a print face", all(b["status"] == "set" for b in pf["bodies"]))
chk("nothing overlaps" + (", printer panel included" if "Prusa right side panel" in B else ""), inter["count"] == 0 and not inter["unchecked"], inter["count"])
chk("no body on the Default material", all(b.get("material", "Default") != "Default" for b in B.values()))
if "Prusa right side panel" in B:
    pn = B["Prusa right side panel"]["bbox"]
    chk("panel face on z = 0, recess 80 + 1 mm behind", abs(pn["max"][2]) < 0.02 and abs(pn["min"][2]+81) < 0.02)
    chk("panel x/y where parameters.json puts it", all(abs(a-b) < 0.1 for a, b in zip(pn["min"][:2]+pn["max"][:2],
        g.to_model(P["panel_x"][0], P["panel_z"][0])+g.to_model(P["panel_x"][1], P["panel_z"][1]))))
else: print("note: checked without the printer panel (cad/reference/SOURCES.md says how to get it)")
ring = lambda a, b: 4*(XO-a)*(YO-a) - 4*(XO-b)*(YO-b)
nubsec = lambda: P["nub_out"]*P["nub_tip"] + P["nub_out"]**2/2 - P["nub_chamfer"]**2/2
o, L, e, ch, t0 = P["nub_out"], P["nub_len"], P["nub_end_slope"], P["nub_chamfer"], P["nub_tip"]
N = 4000; nub = 0                       # integrate section height x plan length over the reach
for i in range(N):
    d = (i+.5)*o/N; nub += (t0+o-d-max(0, d-(o-ch)))*(L-2*e*d/o)*o/N
lapt, lapr = P["lap_t"]*P["lap_len"]*g.ZT, (P["lap_t"]+P["lap_gap"])*(P["lap_len"]+P["lap_end_gap"])*g.ZT
cyl = lambda d, h: math.pi*d*d/4*h
key = P["key_h"]*(P["key_h"]+P["key_crest"])*P["lap_len"]
gd = P["key_h"]+P["key_tip_gap"]-P["lap_gap"]; gw = 2*(P["key_h"]+P["key_clear"]-P["lap_gap"])+P["key_crest"]   # groove depth, mouth width
groove = gd*(gw-gd)*(P["lap_len"]+P["lap_end_gap"])
holes = cyl(*P["cbore"]) + cyl(P["screw_hole_d"], g.LEG-P["cbore"][1]) + cyl(*P["insert_mouth"]) + cyl(P["insert_hole_d"], g.INS0-g.INSB)
exp = (ring(0, T)*g.ZW1 + ring(0, P["rim"])*P["lip_t"]
       - 20*math.pi*g.DR**2*g.DD + 2*nub
       + 4*(lapt-lapr+key-groove-2*holes)
       + (4-math.pi)*((P["corner_r"]-T)**2*g.ZW1 + P["aperture_r"]**2*P["lip_t"] - P["corner_r"]**2*g.ZT))
got = sum(B["Corner "+k]["volume_mm3"] for k in ("TL", "TR", "BL", "BR"))
chk("four corners match the hand-calculated volume (0.1 %)", abs(got-exp)/exp < 1e-3, f"{got:.0f} vs {exp:.0f}")
screws, inserts = ([b for n, b in B.items() if n.startswith(k)] for k in ("Screw ", "Insert "))
sv = cyl(P["screw_d"], P["screw_len"])+cyl(*P["screw_head"])
chk("8 screws, M3x8, and 8 inserts", len(screws) == len(inserts) == 8 and all(abs(b["volume_mm3"]-sv) < 0.1 for b in screws), f"{len(screws)} + {len(inserts)}")
a, b = B["Joint test A"]["volume_mm3"], B["Joint test B"]["volume_mm3"]
jexp = T*g.ZT*(P["lap_len"]+16)+lapt-lapr+key-groove-2*holes
chk("joint test pair is the same joint, by volume", abs(a+b-jexp)/jexp < 1e-3, f"{a+b:.0f} vs {jexp:.0f}")
extra = [(b["volume_mm3"]*d, b["center_of_mass"][2]) for l, d in ((screws, P["steel_density"]), (inserts, P["brass_density"])) for b in l]
w, fl = P["basket_wall"], P["basket_floor"]
cap = 2*(g.BX1-g.BX0-2*w)*(P["basket_h"]-fl)*(P["basket_z"][1]-P["basket_z"][0]-2*w)/1000
D = {"PETG": 1.27}
petg = {k: B[k]["volume_mm3"]/1000*P["petg_density"] for k in ("Corner TL", "Corner TR", "Corner BL", "Corner BR", "Basket L", "Basket R", "Disc test bar", "Joint test A", "Joint test B")}
win = B["Window"]["volume_mm3"]/1000*P["acrylic_density"]
items = [(B[k]["volume_mm3"]*P["petg_density"], B[k]["center_of_mass"][2]) for k in petg if "test" not in k]+[(win*1000, B["Window"]["center_of_mass"][2])]
discs = [b for n, b in B.items() if n.startswith("Disc ") and n != "Disc test bar"]
chk("12 discs, 12 x 3 mm", len(discs) == 12 and all(abs(b["volume_mm3"]-math.pi*108) < 0.1 for b in discs), len(discs))
extra += [(b["volume_mm3"]*P["magnet_density"], 0) for b in discs]
bv = ((g.BX1-g.BX0)*P["basket_h"]*(P["basket_z"][1]-P["basket_z"][0]))-cap*500
chk("baskets match the hand-calculated volume", all(abs(B[k]["volume_mm3"]-bv) < 1 for k in ("Basket L", "Basket R")), round(bv))
s = {"checks": out, "petg_g": {k: round(v) for k, v in petg.items()}, "petg_total_g": round(sum(petg.values())), "window_g": round(win),
     "cover_mass_g": round(sum(m for m, _ in items+extra)/1000), "basket_capacity_cm3": round(cap)}
(ROOT/"cad"/"model_checks_summary.json").write_text(json.dumps(s, indent=1)+"\n")
for c in out: print("[ok]  " if c["ok"] else "[FAIL]", c["check"], c["value"])
print({k: v for k, v in s.items() if k != "checks"}); sys.exit(not all(c["ok"] for c in out))
