# T-1335 · Calls and the caller's own strokes

[Result](../../theories/failed/swim-rhythm.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Place the [S19A](../../SOURCES.md#s19a-retagged-deployment) table and the 23 [S06](../../SOURCES.md#s06-depth-and-posture) tag files in a folder `D` outside the checkout. [Chorus before a dive](../README.md#chorus-before-a-dive) has the download commands. `score.py` checks the hash of the S19A table.

```sh
python3 -I experiments/swim-rhythm/score.py "$D/retagged/codas.csv" "$D/S06" --planted
python3 -I experiments/swim-rhythm/score.py "$D/retagged/codas.csv" "$D/S06" --real
python3 -I experiments/swim-rhythm/bouts.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/swim-rhythm/check.py "$D/retagged/codas.csv" "$D/S06"
```

Expect a planted share of 0.33 found in every set. The real run prints mean `u` .6611, .5844 and .7089 for P1 to P3 and the tags without a comparison. The bout check prints .576 for own calls at 30 s on 591 calls and 109 bouts. The second program removes 102 rows, both copies of 51 codas, and prints .7070 on 10 dates and 345 codas. Each takes about a minute or less.
