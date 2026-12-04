#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CAD="$ROOT/cad"
STL="$CAD/stl"
RUN=(openscad)
if command -v xvfb-run >/dev/null 2>&1; then
  RUN=(xvfb-run -a openscad)
fi
mkdir -p "$STL/case" "$STL/sidebar" "$STL/keycaps" "$STL/assembly"
cd "$CAD"
"${RUN[@]}" -D 'COLORWAY="black"' -o "$STL/case/case_top.stl" case/case_top.scad
"${RUN[@]}" -D 'COLORWAY="black"' -o "$STL/case/case_bottom.stl" case/case_bottom.scad
"${RUN[@]}" -D 'COLORWAY="black"' -o "$STL/case/case_weight.stl" case/case_weight.scad
"${RUN[@]}" -o "$STL/plate.stl" plate/plate.scad
"${RUN[@]}" -D 'COLORWAY="black"' -o "$STL/knob.stl" knob/knob.scad
"${RUN[@]}" -D 'COLORWAY="black"' -o "$STL/sidebar/sidebar_top.stl" sidebar/sidebar_top.scad
"${RUN[@]}" -D 'COLORWAY="black"' -o "$STL/sidebar/sidebar_bottom.stl" sidebar/sidebar_bottom.scad
"${RUN[@]}" -D 'COLORWAY="black"' -o "$STL/sidebar/sidebar_case.stl" sidebar/sidebar_case.scad
for f in keycaps/export_*.scad; do
  base="$(basename "$f" .scad | sed 's/^export_//')"
  "${RUN[@]}" -o "$STL/keycaps/${base}.stl" "$f"
done
python3 "$ROOT/scripts/generate_plate.py"
python3 "$CAD/step/generate_step.py" || true
