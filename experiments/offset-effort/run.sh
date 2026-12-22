#!/bin/sh
# From the repository root, with data and a new output directory outside it.
set -eu
export OPENBLAS_NUM_THREADS=1
p=experiments/offset-effort
D=${1:?input root}
OUT=${2:?fresh output directory}
mkdir "$OUT"
python3 -IB "$p/replay.py" "$D" "$OUT"
python3 -IB "$p/validate.py" "$D/S01/sperm-whale-dialogues.csv" "$OUT/independent.csv" \
    --compare "$OUT/paired.csv" > "$OUT/validation.txt"
python3 -IB "$p/subsets.py" "$D" "$OUT" > "$OUT/subsets.txt"
python3 -IB "$p/validate_subsets.py" "$D/S01/sperm-whale-dialogues.csv" "$OUT/independent-subsets.csv" \
    --compare "$OUT/subsets.csv" >> "$OUT/subsets.txt"
python3 -IB "$p/geometry.py" "$D" "$OUT" > "$OUT/geometry.txt"
python3 -IB "$p/design.py" "$OUT" > "$OUT/design.txt"
python3 -IB "$p/check.py" "$OUT" > "$OUT/check.txt"
python3 -IB "$p/small.py" "$OUT"
cat "$OUT/validation.txt" "$OUT/subsets.txt" "$OUT/design.txt" "$OUT/check.txt"
