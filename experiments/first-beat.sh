#!/bin/sh
set -eu
D="${1:?Input directory with S19A and clickspec.csv}"
M="${2:?Input directory with nine S04 May spreadsheets}"
O="${3:?Output directory}"
export OPENBLAS_NUM_THREADS=1
mkdir -p "$O/evidence" "$O/recount"
python3 -IB experiments/first_beat.py "$D" "$O/evidence" > "$O/evidence/run.log"
python3 -IB experiments/first_beat_recount.py "$D/dswp-2014-2016-retagged-maor-2025.csv" "$O/recount" > "$O/recount/run.log"
python3 -IB experiments/first_beat_verify.py "$O/recount" "$O/evidence"
python3 -IB experiments/first_beat_solve.py "$O/evidence"
python3 -IB experiments/first_beat_advance.py "$O/recount" > "$O/recount/advance.log"
python3 -IB experiments/first_beat_audit.py "$D" "$O/evidence" > "$O/evidence/audit.log"
python3 -IB experiments/first_beat_control.py "$D" "$O/evidence" "$M"
python3 -IB experiments/first_beat_alarm.py "$D" "$O/evidence" > "$O/evidence/alarm.log"
python3 -IB experiments/first_beat_match.py "$D" "$O/evidence" > "$O/evidence/match.log"
python3 -IB experiments/first_beat_phase.py "$D" "$O/evidence" > "$O/evidence/phase.log"
python3 -IB experiments/first_beat_phase_check.py "$D" "$O/evidence" > "$O/evidence/phase-check.log"
if [ "$#" -ge 4 ]; then
    python3 -IB experiments/first_beat_examples.py "$D" "$O/evidence" "$4" > "$O/evidence/examples.log"
fi
python3 -IB experiments/first_beat_due.py "$D" "$O/evidence" > "$O/evidence/due.log"
