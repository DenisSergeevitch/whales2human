#!/bin/sh
set -eu
study=$(cd "$(dirname "$0")" && pwd)
python3 -I "$study/fetch.py" data
python3 -I "$study/match.py" data > matches.txt
for mode in motion strict output retrospective; do
    for v in S19 S01; do
        python3 -I "$study/followup.py" data "$mode" "$v" > "$v-$mode.log"
    done
done
python3 -I "$study/compare.py" > differences.txt
for v in S19rec S01mask; do
    python3 -I "$study/followup.py" data motion "$v" > "$v-motion.log"
done
for v in S19 S01 S19rec; do
    python3 -I "$study/followup.py" data motion "$v" same.json > "$v-same.log"
    if [ "$v" != S19rec ]; then
        python3 -I "$study/followup.py" data motion "$v" motion.json > "$v-common.log"
    fi
done
grep '^main' S*-*.log
cat S19-nested.csv S01-nested.csv
