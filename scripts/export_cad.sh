#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CAD="$ROOT/cad"
STL="$CAD/stl"
OPENSCAD="${OPENSCAD:-/usr/bin/openscad}"
export OPENSCADPATH="$CAD/common"

mkdir -p "$STL/case" "$STL/sidebar" "$STL/keycaps" "$CAD/plate" "$CAD/step" "$ROOT/mechanical" "$ROOT/docs/renders"

run_scad() {
  local out="$1"
  local src="$2"
  echo "→ $(basename "$out")"
  if command -v xvfb-run >/dev/null 2>&1; then
    xvfb-run -a "$OPENSCAD" -o "$out" "$src"
  else
    "$OPENSCAD" -o "$out" "$src"
  fi
}

cd "$CAD"

run_scad "$STL/case/case_top.stl" case/case_top.scad
run_scad "$STL/case/case_bottom.stl" case/case_bottom.scad
run_scad "$STL/case/case_weight.stl" case/case_weight.scad
run_scad "$STL/case/case_assembly.stl" case/case.scad
run_scad "$STL/plate.stl" plate/plate.scad
run_scad "$STL/knob.stl" knob/knob.scad
run_scad "$STL/sidebar/sidebar_top.stl" sidebar/sidebar_top.scad
run_scad "$STL/sidebar/sidebar_bottom.stl" sidebar/sidebar_bottom.scad
run_scad "$STL/sidebar/sidebar_case.stl" sidebar/sidebar_case.scad

for f in keycaps/export_*.scad; do
  base="$(basename "$f" .scad | sed 's/^export_//')"
  run_scad "$STL/keycaps/${base}.stl" "$f"
done
run_scad "$STL/keycaps/keycaps_set.stl" keycaps/keycaps_set.scad

python3 "$ROOT/scripts/generate_plate.py"
python3 "$CAD/step/generate_step.py"
python3 "$ROOT/scripts/render_previews.py"

find "$STL" -name '*.log' -delete

echo "CAD export complete."
find "$CAD" "$ROOT/mechanical" "$ROOT/docs/renders" "$ROOT/scripts" \
  \( -name '*.scad' -o -name '*.stl' -o -name '*.step' -o -name '*.dxf' -o -name '*.svg' -o -name '*.png' -o -name '*.py' -o -name '*.sh' -o -name '*.json' \) \
  -type f | sort | while read -r f; do
  printf "%10s  %s\n" "$(du -h "$f" | cut -f1)" "$f"
done
