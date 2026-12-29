#!/usr/bin/env bash
# What seven starting times that are an hour early change in the output of finished programs.
#
#   bash experiments/hour-early/changes.sh D > experiments/hour-early/changes.txt
#
# D holds S19A/dswp-2014-2016-retagged-maor-2025.csv, S06/, S01/, S82R/Results.xlsx and S429C/clall.txt, named as in experiments/README.md.
# Set PYTHON to choose the interpreter. It needs numpy, scipy, pandas and openpyxl. About a minute.
set -eu
if [ "${1:-}" = "--help" ] || [ $# -ne 1 ]; then sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'; exit 0; fi
D=$1; P=${PYTHON:-python3}; E=experiments; T=$D/S19A/dswp-2014-2016-retagged-maor-2025.csv; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
cd "$(dirname "$0")/../.."
one() { name=$1; shift; { echo "## $name"; "$P" -I $E/hour-early/hour.py diff "$@" 2> "$W/$name.err"; tail -1 "$W/$name.err"; echo; } > "$W/$name.txt"; }
one sleepers-face $E/sleepers-face/sun.py "$D/S06" "$T" &
one joint-starts-by-stage $E/joint-starts-by-stage/posthoc.py "$D" &
one two-listeners $E/two_listeners.py "$T" "$D/S82R/Results.xlsx" &
one offbeat $E/offbeat.py "$D" &
one labels-use-clock $E/labels-use/clock.py "$T" &
one playback-size $E/playback-size/plays.py structure "$T" "$D/S06" &
one ship-noise-counts $E/ship-noise-classifier/review_check.py "$D/S82R/Results.xlsx" counts &
one ship-noise-dates $E/ship-noise-classifier/review_check.py "$D/S82R/Results.xlsx" dates 999 5 &
wait
one identity-turn $E/identity_coda_turn.py "$T" "$D/S06" &
one identity-turn-recount $E/identity_coda_turn_check.py "$T" "$D/S06" &
one identity-turn-review $E/identity_coda_turn_review.py "$T" "$D/S06" &
one dive-depth $E/dive_depth.py "$D" --test --details &
one unanswered-turn-latency $E/unanswered_turn_latency.py "$T" "$D/S06" &
one playback-size-after $E/playback-size/after.py "$T" "$D/S06" &
wait
one named-hunt-pace $E/recheck-named-hunt-pace/score.py "$D/S429C/clall.txt" "$T" $E/behaviour-labels/deployments.csv
one named-hunt-pace-recount $E/recheck-named-hunt-pace/check.py "$D/S429C/clall.txt" "$T" $E/behaviour-labels/deployments.csv
# The time budget reads the table that clock.py makes, so it runs once more beside a table with the hour added. It tries four ways to mend
# 19 and 31 March by itself. Of the published ones the fourth is right for these two days, and with the hour added the first, which mends nothing.
part() { awk -v b="-- $1" '$0 == b { on = 1; next } /^-- / || /^$/ { on = 0 } on'; }
mkdir "$W/new"; cp -R $E/labels-use $E/behaviour-labels "$W/new/"
"$P" -I $E/hour-early/hour.py run $E/labels-use/clock.py "$T" > "$W/new/labels-use/clock.csv" 2> "$W/clock.err"
"$P" -I $E/labels-use/budget.py | part "19 March: 078a written an hour early; 31 March: 090b written an hour early" > "$W/old.txt"
"$P" -I "$W/new/labels-use/budget.py" | part "as written (cannot be right)" > "$W/new.txt"
{ echo "## labels-use-budget"; diff "$W/old.txt" "$W/new.txt" | grep '^[<>]' | sed 's/^</-/; s/^>/+/' || true; echo; } > "$W/labels-use-budget.txt"
for n in sleepers-face joint-starts-by-stage two-listeners offbeat labels-use-clock labels-use-budget identity-turn identity-turn-recount identity-turn-review dive-depth \
         unanswered-turn-latency playback-size playback-size-after ship-noise-counts ship-noise-dates named-hunt-pace named-hunt-pace-recount; do
  grep -v '^[-+]matched rotation' "$W/$n.txt"                  # offbeat lists every way to turn its cases, 17,000 lines
done
