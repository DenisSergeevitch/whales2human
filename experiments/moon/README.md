# T-1365 · Calls and the moon

[Result](../../theories/failed/moon.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. Download the [S02](../../SOURCES.md#s02-pacific-codas) Pacific table, the [S782M](../../SOURCES.md#s782m-mediterranean-dialects) analyzed codas and `DominicaCodas.csv` from [S01](../../SOURCES.md#s01-dominica-dialogues) into a folder `D` outside the checkout. `score.py` checks their digests, so run it first.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01.csv"
python3 -I experiments/moon/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" --planted
python3 -I experiments/moon/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" --real
python3 -I experiments/moon/check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
```

The planted run finds a 10% change in .383 and .393 of sets. The real run prints Pacific correlations of −0.048 and −0.061 with p .5813 and .4557. The second program prints −0.039 and −0.070. Each takes a few seconds.
