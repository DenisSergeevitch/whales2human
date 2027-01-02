#!/bin/sh
# Every printed number but those of gate1.txt, from tables/ alone, without sound.   sh again.sh
# Needs Python 3.12 or newer with NumPy, SciPy, Numba and SoundFile. Takes a few minutes on four cores.
set -e
cd "$(dirname "$0")"; D=$(mktemp -d)
python3 bundle.py unpack "$D"
python3 score.py blind "$D" > "$D/blind.txt" & a=$!
python3 score.py trial "$D" > "$D/trial.txt" & b=$!
python3 score.py open "$D" > "$D/count.txt" & c=$!
python3 fresh.py open "$D" words_A.csv words_B.csv > "$D/fresh.txt" & d=$!
wait $a; wait $b; wait $c; wait $d
python3 attack.py "$D" words_A.csv words_B.csv > "$D/attack.txt" & a=$!
python3 extra.py "$D" words_A.csv words_B.csv > "$D/extra.txt" & b=$!
python3 site.py "$D" words_A.csv words_B.csv > "$D/site.txt" & c=$!
wait $a; wait $b; wait $c
r=0; for f in blind trial count fresh attack extra site; do if cmp -s "$D/$f.txt" "$f.txt"; then echo "$f.txt is the same"; else echo "$f.txt differs:"; diff "$D/$f.txt" "$f.txt" || r=1; fi; done
exit $r
