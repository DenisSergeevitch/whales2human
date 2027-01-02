#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
py=${PYTHON:-python3}
out=$(mktemp -d)
echo "Keep local timing tables in $out"
"$py" -IB first.py "$1" "$out" > "$out/first.txt"
"$py" -IB check.py "$1" "$out" > "$out/replay.txt"
for table in results/*.tsv results/replay.txt; do
    cmp "$table" "$out/${table##*/}"
done
echo "Five dates, 20 buoy recordings, all published checks matched."
