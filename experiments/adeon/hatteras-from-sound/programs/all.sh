# sh all.sh stem : the whole score from the click files, in the order of the plan; parts that do not depend on each other run side by side in the shared slots
S=$1; R=$ROOT; PY=$R/venv/bin/python; h(){ $PY $R/tools/heavy.py -- $PY -I "$@" 2>/dev/null; }
h work/chain.py $S > $S-chain.txt; cat $S-chain.txt
for p in main turn twice; do h work/score.py $S $p > $S-$p.txt & done
for w in 0 60 120 180 240 300; do h work/tilts.py $S $w > $S-tilt-$w.txt & done
for k in 1 2 3 4; do h work/overlay.py $S 50 $k > $S-overlay-$k.txt & done
wait
