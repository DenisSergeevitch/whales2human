#!/bin/sh
set -eu
out=$(mktemp -d)
python3 -I score.py > "$out/results.txt"
python3 -I bounds.py > "$out/bounds.txt"
python3 exact.py > "$out/exact.txt"
for name in results bounds exact; do
    cmp "$out/$name.txt" "$name.txt"
done
echo 'Three outputs agree'
