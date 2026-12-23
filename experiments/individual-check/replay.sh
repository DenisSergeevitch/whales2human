#!/bin/sh
# Usage from the repository root with the original input directory and a scratch folder.
set -eu
D=$1
O=$2
export OPENBLAS_NUM_THREADS=1
mkdir -p "$O/check"
python3 -IB experiments/individual_sound.py "$D" "$O" > "$O/report.txt"
python3 -IB experiments/individual_followup.py "$D" "$O" > "$O/followup.txt"
python3 -IB experiments/individual-check/check.py "$D" "$O/check" > "$O/independent.txt"
python3 -IB experiments/individual-check/compare.py "$O" "$O/check"
python3 -IB experiments/individual-check/balance.py "$D" "$O/exchange.csv" "$O/check" > "$O/balance.txt"
