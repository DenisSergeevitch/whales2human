#!/bin/sh
# Pass input root, directory of the five pinned Python files and a NEW output directory.
set -eu
D=$1
C=$2
OUT=$3
mkdir "$OUT"
export OPENBLAS_NUM_THREADS=1
P=experiments/linked-answers
A=$D/S01/sperm-whale-dialogues.csv
B=$D/S19A/dswp-2014-2016-retagged-maor-2025.csv
python3 -IB "$P/count_history.py" "$D" "$C/other_count.py" > "$OUT/count.txt"
python3 -IB "$P/linked722.py" "$C/stale_gap.py" "$A" > "$OUT/stale.txt"
python3 -IB "$P/recompute722.py" "$C/stale_gap.py" "$A" > "$OUT/reissue.txt"
python3 -IB "$P/linked_binary.py" "$D" "$C/rhythm-bend.py" "$C/missed_beat.py" > "$OUT/binary.txt"
python3 -IB "$P/width_bound.py" "$C/opening_width.py" "$B" > "$OUT/width.txt"
python3 -IB "$P/width_features.py" "$C/opening_width.py" "$B" > "$OUT/features.txt"
