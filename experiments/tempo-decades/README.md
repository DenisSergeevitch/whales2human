# T-1421 · Speed of calls over decades

[Result](../../theories/current/tempo-decades.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and openpyxl. Tested on 3.14.11, 2.5.5, 3.1.2 and 3.1.5. Download three tables into a folder `D` outside the checkout: [S28V](../../SOURCES.md#s28v-caribbean-repertoires), [S782M](../../SOURCES.md#s782m-mediterranean-dialects) and [S02](../../SOURCES.md#s02-pacific-codas). `score.py` checks their digests.

```sh
curl -fLsS https://ndownloader.figshare.com/files/35056751 -o "$D/S28V.xlsx"
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
python3 -I experiments/tempo-decades/score.py "$D/S28V.xlsx" "$D/S782M.csv" "$D/S02.csv" --shuffled
python3 -I experiments/tempo-decades/score.py "$D/S28V.xlsx" "$D/S782M.csv" "$D/S02.csv" --real
python3 -I experiments/tempo-decades/check.py "$D/S28V.xlsx" "$D/S782M.csv" "$D/S02.csv"
```

Expect −4.3% per decade with p 0.0620 for Caribbean `1+1+3`, −4.4% with p 0.0366 for the Pacific, and D1 at p 0.1428. Pacific calls without a clan (`#N/A`, 682 rows) are left out of both programs. Each takes under a minute.
