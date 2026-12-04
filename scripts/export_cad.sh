#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CAD="$ROOT/cad"
STL="$CAD/stl"
RUN=(openscad --export-format asciistl)
mkdir -p "$STL/case" "$STL/sidebar" "$STL/keycaps" "$STL/assembly"
python3 "$ROOT/scripts/layout60.py"
cd "$CAD"
"${RUN[@]}" -o "$STL/case/case.stl" case/case.scad
"${RUN[@]}" -o "$STL/case/case_bottom.stl" case/case_bottom.scad
"${RUN[@]}" -o "$STL/plate.stl" plate/plate.scad
"${RUN[@]}" -o "$STL/knob.stl" knob/knob.scad
"${RUN[@]}" -o "$STL/sidebar/sidebar_case.stl" sidebar/sidebar_case.scad
"${RUN[@]}" -o "$STL/sidebar/sidebar_bottom.stl" sidebar/sidebar_bottom.scad
for f in keycaps/export_*.scad; do
  base="$(basename "$f" .scad | sed 's/^export_//')"
  "${RUN[@]}" -o "$STL/keycaps/${base}.stl" "$f"
done
python3 "$ROOT/scripts/generate_plate.py"
"${CQ_PYTHON:-python3}" "$CAD/step/generate_step.py" || true
