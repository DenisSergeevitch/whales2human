# T-1644 · Simple ratios in the rhythm of calls

[Result](../../theories/failed/ratios.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. `check.py` needs only the standard library. Get [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects) and `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues) as the [moon test](../moon/README.md) says. `score.py` checks their digests.

```sh
python3 -I experiments/ratios/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" --planted
python3 -I experiments/ratios/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" --real
python3 -I experiments/ratios/check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
```

Expect 15% on the beat against 24% in the Pacific, and 24% against 23% in the other two seas. All three take less than a minute together.
