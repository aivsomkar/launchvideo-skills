#!/bin/bash
# Contact sheets of a reference film, dense enough to see how things appear, not only what appears.
#   ref_sheets.sh reference.mp4 out_dir [fps=4]
set -euo pipefail
IN="$1"; OUT="${2:?out dir}"; FPS="${3:-4}"
mkdir -p "$OUT"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
t=0; n=0
while (( $(echo "$t < $DUR" | bc -l) )); do
  ffmpeg -v error -y -ss "$t" -t 6 -i "$IN" -vf "fps=$FPS,scale=640:-2,tile=6x4" -frames:v 1 "$OUT/sheet-$(printf %02d $n).jpg"
  t=$(echo "$t + 6" | bc -l); n=$((n + 1))
done
echo "$n sheets in $OUT (each is 6 s at $FPS frames a second, left to right, top to bottom)"
