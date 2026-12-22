#!/usr/bin/env bash
# Rebuild the SolidCraft model, STEP and print STLs from design/parameters.json, then check them.
#   tools/make_cad.sh
# Needs solidcraft-cli on PATH. Memory is capped at 10 GB (systemd-run), as agreed for this machine.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/geometry.py          # dimension checks (exits 1 on a failure)
python3 tools/build_cad.py
mkdir -p cad/stl && rm -f cad/stl/*.stl
cap=(systemd-run --user --scope -q -p MemoryMax=10G)
command -v systemd-run > /dev/null || cap=()
# the published model has no Prusa geometry; with the panel STEP present, a local copy with it is built and checked too
model=cad/pco_filament_cover.sc
if [ -f cad/build/with_panel.json ]; then
  mkdir -p cad/local
  "${cap[@]}" solidcraft-cli run cad/build/with_panel.json --quiet --save cad/local/with_printer_panel.sc > /dev/null & p=$!
fi
"${cap[@]}" solidcraft-cli run cad/build/cover.json --save cad/pco_filament_cover.sc
if [ -n "${p:-}" ]; then wait $p; model=cad/local/with_printer_panel.sc; fi
# the model and STL checks do not depend on each other: run them side by side
"${cap[@]}" solidcraft-cli run cad/build/checks.json --in "$model" --results --quiet --json-out cad/model_checks.json > /dev/null & a=$!
python3 tools/check_stl.py & s=$!
wait $a; wait $s
python3 tools/check_model.py
