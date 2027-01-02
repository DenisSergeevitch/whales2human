#!/bin/sh
set -eu
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 AUDIO_DIR NEW_OUTPUT_DIR" >&2
    exit 2
fi
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -- "$2"
python3 "$here/noise_study.py" "$1" "$2/dev.csv"
python3 "$here/noise_confirm.py" "$1" "$2/confirm.csv" > "$2/confirm.txt"
python3 "$here/noise_stress.py" "$1" "$2" > "$2/stress.txt"
python3 "$here/noise_final.py" "$1" "$2" > "$2/final.txt"
for ref in "$here"/noise-results/*; do
    cmp "$ref" "$2/${ref##*/}"
done
python3 "$here/noise_check.py" "$1"
