#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BLENDER="${BLENDER:-blender}"
SAMPLES="${SAMPLES:-128}"
OUT="$ROOT/docs/renders/silver"
mkdir -p "$OUT"
python3 "$ROOT/scripts/layout60.py"
python3 "$ROOT/scripts/generate_textures.py"
"$BLENDER" -b --factory-startup --python "$ROOT/scripts/blender_render_silver.py" -- --view assembly-attached --check "$ROOT/docs/collision_report.json"
for v in assembly-attached assembly-detached assembly-exploded assembly-top connector-closeup knob-closeup screens-closeup legends-closeup; do
  "$BLENDER" -b --factory-startup --python "$ROOT/scripts/blender_render_silver.py" -- --view "$v" --samples "$SAMPLES" --out "$OUT/$v.png"
done
cp "$OUT/assembly-attached.png" "$ROOT/docs/renders/assembly-silver.png"
python3 "$ROOT/scripts/png_to_svg.py" jpeg "$OUT"/*.png "$ROOT/docs/renders/assembly-silver.png"
