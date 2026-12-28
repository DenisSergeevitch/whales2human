#!/bin/sh
# The results that rescore.sh and planned.sh do not make, with equal values in three orders: the rules for "surely two whales" (../two-ends), the forecasts of the next minutes
# (forecast.py of #2331) and the planned tests of ../dive-step, ../newcomer-depth, reach.py, season.py and tide_depth.py.
#    sh ties_later.sh OUT FORECAST        OUT as ties_all.sh left it, FORECAST the folder experiments of a branch that has forecast/ and leaders/
set -e
O=$(cd "$1" && pwd); F=$(cd "$2" && pwd); X=$(cd "$(dirname "$0")/.." && pwd)
one() {
  way=$1; W="$O/$way/later"; mkdir "$W"
  cp -r "$X/adeon" "$X/moves-together" "$X/depth-ahead" "$X/own-recorder" "$X/two-ends" "$X/dive-step" "$X/newcomer-depth" "$W/"; cp -r "$F/forecast" "$F/leaders" "$W/"
  A=""; for n in ble384 ble705 ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532; do A="$A $n=$O/$way/checked/$n.pkl"; done
  P="$O/$way/plain"
  cd "$W/two-ends"
  python3 ends.py ends.csv.gz "$O/$way/scores/tables/whales.csv" $A
  python3 more.py table more.csv.gz $A
  python3 again.py sure > "$O/$way/scores/sure-depth.txt"
  python3 more.py score > "$O/$way/scores/sure-course-pace.txt"
  python3 broken.py > "$O/$way/scores/sure-hardest-rule.txt"
  cd "$W/forecast"
  python3 minutes.py 2017-2018.csv.gz "$P/ble501.pkl" "$P/ble508.pkl" "$P/sav505.pkl" "$P/sav510.pkl" "$P/wil379.pkl" "$P/wil511.pkl"
  python3 minutes.py 2018-2019.csv.gz "$P/ble384.pkl" "$P/sav509.pkl" "$P/wil504.pkl"
  python3 minutes.py 2019-2020.csv.gz "$P/ble705.pkl" "$P/sav679.pkl" "$P/wil532.pkl" "$P/chb706.pkl"
  python3 forecast.py test > "$O/$way/scores/next-minutes.txt"
  A=""; B=""
  for n in ble705 ble508 ble501 wil504 wil532 wil379 wil511 sav509 sav679 sav505 sav510 chb706; do A="$A $n=$P/$n.pkl"; done
  for n in ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532 chb706; do B="$B $n=$O/$way/checked/$n.pkl"; done
  cd "$W/dive-step"; python3 step.py table test.csv.gz $A; python3 step.py score test.csv.gz > "$O/$way/scores/planned-dive-step.txt"
  cd "$W/newcomer-depth"; python3 newcomer.py table test.csv $B; python3 newcomer.py score test.csv > "$O/$way/scores/planned-newcomers.txt"
  A=""; for n in ble705 ble508 ble501; do A="$A $n=$P/$n.pkl"; done
  cd "$W/adeon"; python3 tide_depth.py table tide.csv $A; python3 tide_depth.py score tide.csv > "$O/$way/scores/planned-tide.txt"
  python3 season.py "$P/ble508.pkl" "$P/ble501.pkl" "$P/wil511.pkl" "$P/wil379.pkl" > "$O/$way/scores/planned-group-course.txt"
  T="$P/ble705.pkl $P/sav679.pkl $P/wil532.pkl $P/chb706.pkl $P/ble501.pkl $P/ble508.pkl $P/sav505.pkl $P/sav510.pkl $P/wil379.pkl $P/wil511.pkl"
  cd "$W/moves-together"; python3 hour.py make tested.csv $T > /dev/null; python3 reach.py tested.csv > "$O/$way/scores/planned-reach.txt"
  cd "$O"; rm -r "$W"; echo "$way done"
}
for way in machine come behind; do [ -f "$O/$way/scores/planned-reach.txt" ] || one $way & done
wait
