# T-1512 · Calls covered by the wearer's own calls, and stretches without annotation

[Result](../../theories/current/covered-calls.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Inputs: the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture).

```sh
python3 -I experiments/covered/score.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/covered/check.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/covered/missing.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/covered/around.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/covered/runs.py "$D/retagged/codas.csv" "$D/S06"
```

Expect 28 of 30 and 30 of 30 covered calls, 26 of 26 in the second program, and 0 of 54 below 400 m, all of them far from any annotation of that tag. `missing.py` was written after the score and `around.py` after review. `runs.py`, also after review, counts the 30 calls as 15 overlaps and draws whole runs (−16 to +5 points). `around.py` gives the distance to the nearest listed call and the pairs left out of the test. In `check.py` the line for sw078 rests on a chance match of clocks and is not used. Each takes seconds.
