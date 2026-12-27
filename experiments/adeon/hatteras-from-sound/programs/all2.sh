S=out/second/s; R=$ROOT; PY=$R/venv/bin/python; h(){ $PY $R/tools/heavy.py -- $PY -I "$@" 2>/dev/null; }
h work/second.py out/first/h $S > $S-chain.txt
for p in main turn twice; do h work/score.py $S $p > $S-$p.txt & done
for w in 0 60 120 180 240 300; do h work/second.py out/first/h $S $w > $S-tilt-$w.txt & done
for k in 1 2 3 4; do h work/overlay.py $S 50 $k > $S-overlay-$k.txt & done
for k in 0 1 2; do h work/noise_all.py $S $k 3 $S-na-$k.csv & done
wait; h work/compare.py $S data/theirs/far-first-test.csv.gz > $S-compare.txt; h work/overlay_sum.py $S > $S-overlay.txt; h work/rhythm.py $S > $S-rhythm.txt; h work/extra.py $S > $S-extra.txt; h work/turn2.py $S > $S-turn2.txt
