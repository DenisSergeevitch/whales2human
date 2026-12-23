# T-1427 · Timing error and the length of a gap

[Result](../../theories/current/weber.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. `check.py` needs only the standard library. Download two tables into a folder `D` outside the checkout: [S02](../../SOURCES.md#s02-pacific-codas) and `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues). `score.py` checks their digests.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01.csv"
python3 -I experiments/weber/score.py "$D/S02.csv" "$D/S01.csv" --simulated
python3 -I experiments/weber/score.py "$D/S02.csv" "$D/S01.csv" --real
python3 -I experiments/weber/check.py "$D/S02.csv" "$D/S01.csv"
```

Expect beta of +0.71 and +0.58 with the marking error removed and +0.26 and +0.28 as marked. Each takes under half a minute.
