#!/bin/sh
set -eu
data=$(cd "$1" && pwd)
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/run.txt" && rmdir "$tmp"' EXIT
for part in score:results density:density latency:latency check:check fragments:fragments
do
    python3 -I -B "${part%:*}.py" "$data" > "$tmp/run.txt"
    diff -u "${part#*:}.txt" "$tmp/run.txt"
    echo "${part%:*} OK"
done
