# T-1404 · Endings and events

[Result](../../theories/failed/ending-change.md) · [First plan](plan.md) · [Second plan](plan-2.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. `check.py` needs only the standard library. Place the [S19A](../../SOURCES.md#s19a-retagged-deployment) table and the 23 [S06](../../SOURCES.md#s06-depth-and-posture) tag files in a folder `D` outside the checkout. [Chorus before a dive](../README.md#chorus-before-a-dive) has the download commands.

```sh
python3 -I experiments/ending-change/score.py "$D/retagged/codas.csv" "$D/S06" --planted
python3 -I experiments/ending-change/score.py "$D/retagged/codas.csv" "$D/S06" --real
python3 -I experiments/ending-change/check.py "$D/retagged/codas.csv"
python3 -I experiments/ending-change/same_distance.py "$D/retagged/codas.csv"
python3 -I experiments/ending-change/move.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/ending-change/interval.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/ending-change/move_check.py "$D/retagged/codas.csv" "$D/S06"
```

Expect 1,956 pairs, C3 for Ending at +0.222 with p 0.0025, M1 at +0.092 with p 0.1382 and M4 at +0.013 with p 0.9115. Each takes under a minute.
