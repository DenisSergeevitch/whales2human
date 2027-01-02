#!/bin/sh
set -eu
out=$(mktemp -d)
python3 -I -B specificity.py "$1" > "$out/results.txt"
python3 -I -B edge.py "$1" > "$out/common.txt"
cmp results.txt "$out/results.txt"
cmp common.txt "$out/common.txt"
head -n 4 "$out/common.txt" | cmp edge.txt -
python3 -I -B check.py "$1"
python3 -I -B history.py "$1" > "$out/history.txt"
cmp history.txt "$out/history.txt"
