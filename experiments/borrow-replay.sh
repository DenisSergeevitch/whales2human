#!/bin/sh
set -eu
D="${1:?Input directory with three CSVs and wav/}"
O="${2:?Output directory}"
mkdir -p "$O"
python3 -IB experiments/borrow.py "$D" "$O" > "$O/run.log"
python3 -IB experiments/borrow_recount.py "$D/dswp-2014-2016-retagged-maor-2025.csv" "$D/Haifa_annotations.csv" "$O" > "$O/recount.log"
python3 -IB experiments/borrow_slot.py "$D/Haifa_annotations.csv" > "$O/slot.txt"
python3 -IB experiments/borrow_audit.py "$D" "$O" > "$O/audit.log"
tail -n 1 "$O/recount.log"
