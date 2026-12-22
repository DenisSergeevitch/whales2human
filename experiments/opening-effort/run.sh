#!/bin/sh
# From repository root. Pass input root, a new results directory and optional job count.
set -eu
D=$1
OUT=$2
JOBS=${3:-1}
mkdir "$OUT"
export OPENBLAS_NUM_THREADS=1
P=experiments/opening-effort
python3 -IB "$P/replay.py" "$D" "$OUT" --verify > "$OUT/replay.txt"
python3 -IB "$P/coverage.py" "$D" "$OUT/coverage.csv"
for stage in screen verify stress
do
    for r in 0 1
    do
        printf '%s\n' 1 2 4 | xargs -n 1 -P "$JOBS" python3 -IB "$P/simulate.py" "$D" "$OUT" "$stage" "$r"
        echo "$stage regime $r complete"
    done
done
for stage in calibrate challenge robustness weak
do
    for r in 0 1
    do
        printf '%s\n' 1 2 4 | xargs -n 1 -P "$JOBS" python3 -IB "$P/$stage.py" "$D" "$OUT" "$r"
    done
done
python3 -IB "$P/tables.py" "$OUT"
python3 -IB "$P/variation.py" "$D" "$OUT" > "$OUT/variation.txt"
