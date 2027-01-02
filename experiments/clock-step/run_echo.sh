#!/bin/sh
# Regenerate the final scores. Pass --history to also replay earlier versions.
set -eu
if [ "$#" -lt 2 ] || [ "$#" -gt 3 ] || { [ "$#" -eq 3 ] && [ "$3" != "--history" ]; }; then
    echo "Usage: $0 AUDIO_DIR NEW_OUTPUT_DIR [--history]" >&2
    exit 2
fi
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -- "$2"
python3 "$here/echo_check.py" --smoke
python3 "$here/echo_final.py" "$1" "$2/final.csv" > "$2/final.txt"
if [ "$#" -eq 3 ]; then
    python3 "$here/echo_study.py" "$1" "$2/grid.csv" --version fit > "$2/summary.txt"
    python3 "$here/echo_study.py" "$1" "$2/edges.csv" --version edges > "$2/edges.txt"
    python3 "$here/echo_challenge.py" "$1" "$2/challenge.csv" edges > "$2/challenge.txt"
fi
for output in "$2"/*; do
    cmp "$output" "$here/echo-results/${output##*/}"
done
python3 "$here/echo_check.py" "$1"
