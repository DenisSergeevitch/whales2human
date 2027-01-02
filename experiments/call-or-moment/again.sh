#!/bin/sh
# Every printed number but those of gate1.txt, from tables/ alone, without sound.   sh again.sh
# Needs Python 3.12 or newer with NumPy, SciPy, Numba and SoundFile. About three minutes on four cores.
set -e
cd "$(dirname "$0")"; D=$(mktemp -d); W="words_A.csv words_B.csv"; export OMP_NUM_THREADS=1
python3 bundle.py unpack "$D"
counts() {   # $1: folder for the output
  mkdir -p "$1"
  python3 score.py blind "$D" > "$1/blind.txt" & a=$!
  python3 score.py trial "$D" > "$1/trial.txt" & b=$!
  python3 score.py open "$D" > "$1/count.txt" & c=$!
  python3 fresh.py open "$D" $W > "$1/fresh.txt" & d=$!
  wait $a; wait $b; wait $c; wait $d
  python3 attack.py "$D" $W > "$1/attack.txt" & a=$!
  python3 extra.py "$D" $W > "$1/extra.txt" & b=$!
  python3 site.py "$D" $W > "$1/site.txt" & c=$!
  python3 dates.py "$D" $W > "$1/dates.txt" & d=$!
  wait $a; wait $b; wait $c; wait $d
}
counts "$D/mended"
AS_FIRST=1; export AS_FIRST; counts "$D/first"; unset AS_FIRST
for m in sound blocks; do echo "== only the mend of the $m"; MEND=$m python3 score.py open "$D" | grep "PRIMARY\|all calls\|VERDICT"; MEND=$m python3 fresh.py open "$D" $W | grep "FRESH\|VERDICT"; done > "$D/mended/alone.txt"
r=0
for f in blind trial count fresh attack extra site; do if cmp "$D/first/$f.txt" "$f.txt"; then echo "$f.txt is the same"; else r=1; fi; done
for f in blind trial count fresh attack extra site dates alone; do if cmp "$D/mended/$f.txt" "mended/$f.txt"; then echo "mended/$f.txt is the same"; else r=1; fi; done
exit $r
