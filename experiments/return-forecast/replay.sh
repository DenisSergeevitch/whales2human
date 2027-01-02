#!/bin/sh
set -eu
d=$(CDPATH='' cd "$(dirname "$0")" && pwd)
py=$(printenv PYTHON || echo python3)
export OPENBLAS_NUM_THREADS=1
"$py" -IB "$d/test_edges.py"
"$py" -IB "$d/study.py" "$1" "$2"
"$py" -IB "$d/verify.py" "$1" "$2"
"$py" -IB "$d/check.py" "$2"
diff -ru "$d/results" "$2"
