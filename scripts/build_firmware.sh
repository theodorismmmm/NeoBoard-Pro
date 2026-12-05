#!/usr/bin/env bash
set -euo pipefail
WS=${ZMK_WS:-$HOME/zmk-ws}
CFG=$(cd "$(dirname "$0")/../firmware/zmk-config" && pwd)
OUT=${OUT:-$CFG/../build}
mkdir -p "$OUT"
cd "$WS"
for SH in thekeyboard thekeyboard_sidebar; do
  west build -p always -s zmk/app -d "build/$SH" -b nice_nano_v2 -- -DSHIELD=$SH -DZMK_CONFIG="$CFG/config" -DZMK_EXTRA_MODULES="$CFG"
  cp "build/$SH/zephyr/zmk.uf2" "$OUT/$SH-nice_nano_v2.uf2"
done
ls -la "$OUT"
