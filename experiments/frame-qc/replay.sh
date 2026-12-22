#!/bin/sh
# sh experiments/frame-qc/replay.sh EXTERNAL_S06_DIR FRESH_OUTPUT_DIR
set -eu
Q=$(dirname "$0")
S06=${1:?Supply an external folder with all the S06 MAT files}
OUT=${2:?Supply a new output folder}
if [ -e "$OUT" ]; then
    echo "Please keep earlier scores and use a new output path." >&2
    exit 1
fi
mkdir -p "$OUT"
python3 -I "$Q/tests.py"
for panel in early later; do
    python3 -I "$Q/audit.py" "$S06" "$OUT" "$panel"
    python3 -I "$Q/drift.py" "$S06" "$OUT" "$panel"
    python3 -I "$Q/paired.py" "$S06" "$OUT" "$panel"
    python3 -I "$Q/check_motion.py" "$S06" "$panel" > "$OUT/$panel/independent.csv"
    python3 -I "$Q/verify.py" "$OUT/$panel"
done
python3 -I "$Q/tables.py" "$S06" "$OUT" "$OUT/tables"
