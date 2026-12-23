#!/bin/bash
# score_k343.sh <kernel-slug>  - PHerc0343 known letters, every map of the four mesh-turned renders in that kernel's output.
# Uses the published scorer unchanged (inkrepro/levelling/known_row_eval.py). Writes results/rot/<slug>_k343.csv and .log
# Numbers only; whether a mark is a letter is for a person to judge.
set -u; SLUG=$1; ROOT=$(cd "$(dirname "$0")/../.." && pwd); M=$ROOT/run/kaggle/out/$SLUG/out/maps
SC=/Users/carson/Projects/inkrepro/levelling/known_row_eval.py; REF=$ROOT/ref/pherc343-first-letters
OUT=$ROOT/results/rot; mkdir -p "$OUT"; : > "$OUT/${SLUG}_k343.log"; first=1
for t in k343_L5_lvx k343_L5_m15 k343_L5_m30 k343_L5_m45; do
  maps=$(find "$M" -name "${t}__*__d+0*.tif" | sort); [ -z "$maps" ] && { echo "no maps for $t" | tee -a "$OUT/${SLUG}_k343.log"; continue; }
  uv run -q --with numpy --with tifffile --with imagecodecs --with scipy --with opencv-python-headless python -I "$SC" \
    "$OUT/meshes/$t" "$REF/outputs/concat_w047-w048_R5B2_z9500-11000.tifxyz" \
    "$REF/inputs/concat_w047-w048_R5B2_z9500-11000_letter_boxes.json" $maps --csv "$OUT/${SLUG}_k343_$t.csv" 2>&1 | tee -a "$OUT/${SLUG}_k343.log"
  if [ $first = 1 ]; then head -1 "$OUT/${SLUG}_k343_$t.csv" > "$OUT/${SLUG}_k343.csv"; first=0; fi
  tail -n +2 "$OUT/${SLUG}_k343_$t.csv" >> "$OUT/${SLUG}_k343.csv"
done
