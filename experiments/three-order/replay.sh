#!/bin/sh
set -eu
D="${1:?Input folder}"
O="${2:?Fresh output folder}"
P=experiments/three-order
python3 -IB "$P/coordination.py" "$D" "$O"
python3 -IB "$P/coordination_check.py" "$O"
python3 -IB "$P/missing_voices.py" "$D" "$O"
python3 -IB "$P/missing_voices_check.py" "$D" "$O"
python3 -IB "$P/review_check.py" "$D" "$O"
