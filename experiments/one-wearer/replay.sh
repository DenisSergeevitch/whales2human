#!/bin/sh
set -eu
python3 -I -B tests.py
out=$(mktemp)
trap 'rm -f "$out"' EXIT
for part in score check timing; do
    python3 -I -B "$part.py" "$1" > "$out"
    case "$part" in
      score) cmp results.txt "$out" ;;
      *) cmp "$part.txt" "$out" ;;
    esac
    echo "$part reproduced"
done
