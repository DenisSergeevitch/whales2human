# Replay of T-3671

[Result](../../theories/current/minke-arrival.md) · [plans](plan.md) · Python 3.11 or newer with numpy.

`BOINGS` is the table of T-2687, SHA-256 in [inputs.sha256](inputs.sha256). [from_bucket.py](../boing-answer/from_bucket.py) makes it from one public file of 61 MB. The programs import [cross.py](../minke-then-bryde/cross.py) of T-2804.

```sh
export BOINGS=/path/to/boings.csv
cd experiments/minke-arrival
python3 -I madeup.py listens 0 6              # madeup.txt; also 'same moment', 'recorders lose calls'
python3 -I real.py worlds listens 20 1        # worlds.jsonl; seeds 1 and 2; also nothing, 'same moment', recorders, 'recorder faults'
python3 -I see.py                             # limits, from worlds.jsonl
python3 -I score.py main                      # score.txt
python3 -I score.py a1                        # days drawn again, 50 each: a1 to a4 all cases, b1 to b4 the pooled part (boot.jsonl)
python3 -I attack.py 'deep fault' 6           # attack.txt; the other names are in the program
python3 -I more.py BCD                        # more.txt, experiments B to D; A 1 to A 4 for experiment A
python3 -I last.py real 1                     # last.txt; seeds 1 to 4; faults: last.py 4 1, 8 1, 24 1
python3 -I within.py world listens 25 2       # within_worlds.jsonl; the other kinds: nothing, 'same moment', 'same moment, far weaker', recorders, 'recorder faults'
python3 -I within.py real                     # within.txt, the test inside single calls
python3 -I within.py days 25 1                # within_days.jsonl; seeds 1 to 8
cd recount && python3 -I est.py               # the second agent's program; then gaps.py, geom.py, sim.py, next.py
```

Expect `all 349447 cases, seen/due 0.835 {"s": 0.70…, "gain": 354.38…`. Each command takes seconds to about a minute.

In `score.py`, `score.txt` and `worlds.jsonl` the name "one call, two listeners" is wrong: those rows are pooled over calls. The names are left as they were scored. The comparison inside single calls is `within.py`.
