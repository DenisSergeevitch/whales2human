#!/bin/sh
# The four planned depth tests with the tracks of tracks.py, by the published programs, not one line changed.
#    sh run.sh PLAIN CHECKED OUT
# PLAIN and CHECKED hold NAME.pkl before and after ../adeon/echo_check.py. AMAR384 is not in a test: ahead.py takes a coefficient from it, so its published tracks lie in both.
set -e
P=$(cd "$1" && pwd); C=$(cd "$2" && pwd); mkdir -p "$3"; O=$(cd "$3" && pwd); X=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d)
for d in adeon moves-together depth-ahead depth-elsewhere; do cp -r "$X/$d" "$W/"; done
cd "$W/adeon"
python3 vertical.py "$P/ble705.pkl" "$P/sav679.pkl" "$P/wil532.pkl" > "$O/1-one-minute.txt"
cd ../moves-together
python3 moves.py "$P/ble705.pkl" "$P/sav679.pkl" "$P/wil532.pkl" "$P/ble501.pkl" "$P/ble508.pkl" "$P/sav505.pkl" "$P/sav510.pkl" "$P/wil379.pkl" "$P/wil511.pkl" > "$O/2-up-and-down.txt"
cd ../depth-ahead
A=""; for n in ble384 ble705 ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532; do A="$A $n=$C/$n.pkl"; done
python3 whales.py whales.csv $A > /dev/null
python3 ahead.py score test > "$O/3-later-whale.txt"
cd ../depth-elsewhere
A=""; for n in sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532; do A="$A $n=$C/$n.pkl"; done
python3 elsewhere.py table elsewhere.csv $A > /dev/null
python3 elsewhere.py score elsewhere.csv > "$O/4-elsewhere.txt"
cp ../depth-ahead/whales.csv elsewhere.csv "$O/"
rm -r "$W"
