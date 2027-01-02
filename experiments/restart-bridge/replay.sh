#!/bin/sh
set -eu
out=$(mktemp -d)
python3 -I -B score.py "$1" > "$out/results.txt"
cmp results.txt "$out/results.txt"
python3 -I -B check.py "$1" > "$out/check.txt"
cmp check.txt "$out/check.txt"
cat "$out/check.txt"
python3 -I -B openings.py "$1" > "$out/openings.txt"
cmp openings.txt "$out/openings.txt"
