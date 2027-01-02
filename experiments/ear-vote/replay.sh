#!/bin/sh
set -eu
d=$(mktemp -d)
p=experiments/ear-vote
# Only these upstream definitions are needed. Other functions use Python 3.12 syntax.
sed -n '19,24p;50,53p;137,140p' experiments/echo-ears/after.py > "$d/ear_helpers.py"
export PYTHONPATH="$d${PYTHONPATH:+:$PYTHONPATH}" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B "$p/fit.py" > "$d/pred.csv"
python3 -B "$p/score.py" "$d/pred.csv" > "$d/results.txt"
python3 -B "$p/verify.py" "$d/pred.csv" > "$d/verify.txt"
diff -u "$p/results.txt" "$d/results.txt"
diff -u "$p/verify.txt" "$d/verify.txt"
python3 -B "$p/score.py" "$d/pred.csv" --support > "$d/support.txt"
python3 -B "$p/support_verify.py" "$d/pred.csv" > "$d/support_verify.txt"
diff -u "$p/support.txt" "$d/support.txt"
diff -u "$p/support_verify.txt" "$d/support_verify.txt"
