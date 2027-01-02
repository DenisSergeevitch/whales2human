#!/bin/sh
set -eu
if [ "$#" -ne 2 ]; then
    echo "Usage: sh replay_all.sh FLAC_DIRECTORY NEW_DIRECTORY" >&2
    exit 2
fi
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
mkdir -- "$2"
python3 "$root/check.py"
python3 "$root/replay.py" "$1" "$2/results" > "$2/summary.txt"
python3 "$root/challenge.py" "$1" "$2/results" > "$2/packet.txt"
python3 "$root/audit.py" "$1" "$2/results" > "$2/audit.txt"
python3 "$root/specificity.py" "$1" "$2/results" > "$2/specificity.txt"
for path in summary.txt packet.txt audit.txt specificity.txt results/counts.csv results/field.csv results/short.csv results/trials.csv results/packet_trials.csv results/packet_field.csv results/details.csv results/shifts.csv results/contrast.csv; do
    cmp "$root/$path" "$2/$path"
done
echo 'Four summaries and nine tables match.'
