#!/bin/sh
set -eu
D="${1:?directory with S19A and S06 folder}"
M="${2:?directory with May launch worksheets and two FLAC files}"
L="${3:?directory with S01 folder}"
O="${4:?new output directory}"
export OPENBLAS_NUM_THREADS=1
mkdir -p "$O"
python3 -IB experiments/skipped.py "$D" "$M" "$O/primary" > "$O/primary.log"
python3 -IB experiments/skipped_score.py "$D" "$M" "$O" > "$O/scores.log"
python3 -IB experiments/skipped_audit.py "$D" "$M" "$L" "$O" > "$O/context.log"
python3 -IB experiments/skipped_phase.py "$D" "$M" "$O" > "$O/phase.log"
python3 -IB experiments/skipped_overlap.py "$M" "$O/primary" > "$O/overlap.log"
python3 -IB experiments/skipped_paths.py "$M" "$O/primary" > "$O/paths.log"
python3 -IB experiments/skipped_levels.py "$M" "$O/primary"
python3 -IB experiments/skipped-check/recount.py "$D" "$M" "$O/recount" > "$O/recount.log"
python3 -IB experiments/skipped-check/checks.py "$O/overlap" "$M" > "$O/checks.log"
python3 -IB experiments/skipped-check/compare.py "$O"
