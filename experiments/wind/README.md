# T-1609 · Calls and wind

[Result](../../theories/failed/wind.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. `check.py` needs only the standard library. Get [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects) and `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues) as the [moon test](../moon/README.md) says. The digests are checked.

The wind is in [`wind.csv.gz`](wind.csv.gz): expedition, year moved by −6 to +5, local date and mean wind at 10 m in m/s. SHA-256 of the unpacked table: `056bd886f88584520b975a3ae489eaa174054d7c6028739ef381ec2ce4047148`. `fetch.py` made it from ERA5 through Open-Meteo. It asks 564 times and may have to wait for the limits of the service, so it needs up to 20 minutes. You do not have to run it.

`wind-daily.csv.gz` has the wind at the place of each date (SHA-256 of the unpacked table `495d4d00c9ade0e5df32ae986cbf5b9ef39f51ff673ac99c92ab721d987c3281`). `daily.py` made and scores it, added after review.

```sh
W=experiments/wind/wind.csv.gz
python3 -I experiments/wind/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" $W --planted
python3 -I experiments/wind/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" $W --real
python3 -I experiments/wind/check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" $W
```

```sh
python3 -I experiments/wind/daily.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" experiments/wind/wind-daily.csv.gz --score
```

It gives +5.6% with p 0.2776 for clicks in the Pacific.

For the planned test expect +2.2% with p 0.6724 for clicks, +3.1% with p 0.4933 for length and −2.1 points with p 0.4118 for repeats in the Pacific. Each takes a few seconds.
