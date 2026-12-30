# T-1459 · Calls through a day, and the order of catalogues

[Result](../../theories/failed/session-trend.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy, pandas and openpyxl. Tested on 3.14.11, 2.5.5, 1.18.1, 3.1.2 and 3.1.5. `check.py` needs only the standard library. Download the tables into a folder `D` outside the checkout: [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues), and for the order check [S28V](../../SOURCES.md#s28v-caribbean-repertoires) and [S19A](../../SOURCES.md#s19a-retagged-deployment). [T-1374](../inner-clock/README.md) and [T-1365](../moon/README.md) have download commands. `score.py` checks the digests of its inputs.

```sh
python3 -I experiments/session-trend/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" --shuffled
python3 -I experiments/session-trend/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" --real
python3 -I experiments/session-trend/check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
python3 -I experiments/session-trend/order.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S28V.xlsx" "$D/S19A.csv"
python3 -I experiments/session-trend/ordered.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
python3 -I experiments/session-trend/blocks.py "$D/S01.csv" "$D/S82R.xlsx"
```

`by_whale.py` was added on 29 December 2026. It shows that inside a bout S28V, S01 and S82R list their 2014 to 2016 calls whale by whale. Expect 92.9% against 39.4%, 93.0% against 39.5% and 93.3% against 38.1%. It also needs the workbook of [S82R](../../SOURCES.md#s82r-recording-identifiers).

```sh
python3 -I experiments/session-trend/by_whale.py "$D/S28V.xlsx" "$D/S19A.csv" "$D/S01.csv" "$D/S82R.xlsx"
```

`blocks.py` was added after review and also needs the workbook of [S82R](../../SOURCES.md#s82r-recording-identifiers). It gives 48.1 against 62.9 ms.

`results/first/` holds the superseded output, without 3,077 Pacific calls on 55 days numbered like `TON0001` and with four Dominica dates counted twice.

Expect −0.9% with p 0.3817 for the Pacific, +23.1% for clicks off Dominica, and a ratio of 0.14 for Dominica 2005 to 2010. Each takes under a minute.
