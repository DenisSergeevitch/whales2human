#!/bin/sh
# Every published result that rests on the tracks of lander.whales, with equal values in three orders. See ties.py.
#    sh ties_all.sh D OUT JOBS        D holds NAME.pkl and NAME/clicks for thirteen landers. Goes on where it stopped
set -e
D=$(cd "$1" && pwd); mkdir -p "$2"; O=$(cd "$2" && pwd); H=$(cd "$(dirname "$0")" && pwd); M=$H/../lander-moved
for way in machine come behind; do
  mkdir -p "$O/$way/plain" "$O/$way/checked"
  for n in ble384 ble705 ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532 chb706; do
    [ -f "$O/$way/checked/$n.pkl" ] && continue
    s=--season; [ $n = ble384 ] && s=
    python3 "$H/ties_follow.py" $way "$D/$n.pkl" "$D/$n/clicks" "$M/verticals.json" "$O/$way/$n.pkl" --jobs "$3" $s | tail -1 | sed "s/^/$way $n: /"
    mv "$O/$way/$n.pkl" "$O/$way/plain/$n.pkl"; mv "$O/$way/$n-checked.pkl" "$O/$way/checked/$n.pkl"
  done
  [ -f "$O/$way/scores/planned-forecast.txt" ] || { sh "$M/rescore.sh" "$O/$way/plain" "$O/$way/checked" "$O/$way/scores"; sh "$M/planned.sh" "$O/$way/plain" "$O/$way/scores"; }
  echo "$way scored"
done
