#!/usr/bin/env python3
"""Independent checks on the exported STLs (stdlib only), as they will reach the slicer.

For each file: watertight (every edge used by exactly two facets, consistently), volume and
mass, size against the CORE One bed, lying at z = 0, and the area of down-facing facets that
overhang more than 45 deg from vertical and do not sit on the bed. Exits 1 on a failure.
"""
import json
import math
import struct
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = json.loads((ROOT / "design" / "parameters.json").read_text())
BED = (P["bed_x"], P["bed_y"], P["bed_z"])
OVERHANG_DEG = 45.0
TOL = 0.003   # cos tolerance: exactly 45 deg facets pass despite float rounding (about 45.2 deg)
# Down-facing areas that are allowed, with the reason (mm^2 per file). Anything else fails.
# The joints' round, horizontal holes have a small unsupported arc at the top, which bridges cleanly at this size.
def arcs(*holes):
    return math.pi / 4 * sum(d * h for d, h in holes) * len(P["joint_screw_z"]) * 1.1     # top quarter, 10 % for facets
_leg = P["wall"] - P["lap_t"] - P["lap_gap"]
SCREWED = arcs(P["cbore"], (P["screw_hole_d"], _leg - P["cbore"][1]))
TAB = arcs(P["insert_mouth"], (P["insert_hole_d"], P["insert_hole_depth"] - P["insert_mouth"][1]))
ALLOWED = {f"{n}.stl": (round(a, 1), "tops of the round screw and insert holes") for n, a in (
    ("corner_TL", 2*TAB), ("corner_TR", TAB + SCREWED), ("corner_BR", TAB + SCREWED), ("corner_BL", 2*SCREWED),
    ("joint_test_A", TAB), ("joint_test_B", SCREWED))}


def read_stl(path):
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    tris = []
    for i in range(n):
        vals = struct.unpack_from("<12f", data, 84 + i * 50)
        tris.append((vals[3:6], vals[6:9], vals[9:12]))
    return tris


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def check(path):
    tris = read_stl(path)
    key = lambda v: tuple(round(c, 4) for c in v)
    edges = Counter()
    vol = 0.0
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    over = 0.0
    zmin = min(min(v[2] for v in t) for t in tris)
    for a, b, c in tris:
        for v in (a, b, c):
            for k in range(3):
                lo[k], hi[k] = min(lo[k], v[k]), max(hi[k], v[k])
        ka, kb, kc = key(a), key(b), key(c)
        for e in ((ka, kb), (kb, kc), (kc, ka)):
            edges[e] += 1
        vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
        nrm = cross(sub(b, a), sub(c, a))
        ln = math.sqrt(sum(x * x for x in nrm))
        if ln == 0:
            continue
        area = ln / 2
        nz = nrm[2] / ln
        on_bed = max(a[2], b[2], c[2]) < zmin + 0.01
        # facet points down and is flatter than 45 deg from horizontal -> overhang
        if nz < -math.cos(math.radians(OVERHANG_DEG)) - TOL and not on_bed:
            over += area
    open_edges = sum(1 for (u, w), k in edges.items() if edges.get((w, u), 0) != k)
    size = [hi[k] - lo[k] for k in range(3)]
    fits = (size[0] <= BED[0] and size[1] <= BED[1]) or (size[1] <= BED[0] and size[0] <= BED[1])
    allowed, why = ALLOWED.get(path.name, (0.0, ""))
    res = {
        "file": path.name, "facets": len(tris), "volume_mm3": round(vol, 1),
        "petg_g": round(vol / 1000 * P["petg_density"], 1),
        "size_mm": [round(s, 2) for s in size], "z_min": round(zmin, 3),
        "watertight": open_edges == 0, "fits_bed": fits and size[2] <= BED[2],
        "overhang_mm2": round(over, 2), "overhang_allowed_mm2": allowed, "overhang_note": why,
    }
    res["ok"] = res["watertight"] and res["fits_bed"] and abs(zmin) < 1e-3 and over <= allowed
    return res


def main():
    files = sorted((ROOT / "cad" / "stl").glob("*.stl"))
    results = [check(f) for f in files]
    total = 0.0
    for r in results:
        flag = "ok" if r["ok"] else "FAIL"
        print(f"[{flag}] {r['file']}: {r['size_mm']} mm, {r['petg_g']} g, watertight={r['watertight']}, "
              f"bed={r['fits_bed']}, overhang>45deg={r['overhang_mm2']} mm2"
              + (f" (allowed {r['overhang_allowed_mm2']}: {r['overhang_note']})" if r["overhang_allowed_mm2"] else ""))
        total += r["petg_g"]
    print(f"PETG in the parts: {total:.0f} g")
    (ROOT / "cad" / "stl_checks.json").write_text(json.dumps(results, indent=1) + "\n")
    if not all(r["ok"] for r in results) or not results:
        sys.exit(1)


if __name__ == "__main__":
    main()
