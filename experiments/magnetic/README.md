# T-1481 · Magnetic storms

[Result](../../theories/failed/magnetic.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy. Tested on 3.14.11, 2.5.5, 3.1.2 and 1.18.1. The programs read dates and values with [experiments/moon/score.py](../moon/score.py). Get S02, S782M and S01 as its [README](../moon/README.md) says, as described there. The magnetic index is in [`ap.csv.gz`](ap.csv.gz), a table of the date, daily Ap and eight three-hour ap values from 1 January 1932 to 21 December 2026, taken from [S1481K](../../SOURCES.md#s1481k-magnetic-index) (GFZ, CC BY 4.0). `score.py` checks its digest.

```sh
python3 -I experiments/magnetic/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" experiments/magnetic/ap.csv.gz --planted
python3 -I experiments/magnetic/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" experiments/magnetic/ap.csv.gz --real
python3 -I experiments/magnetic/check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" experiments/magnetic/ap.csv.gz
```

Expect r +0.002 (p 0.98) for length and +0.014 (p 0.86) for clicks in the Pacific. `table.py` made the table from the GFZ file. The saved scores were first made from that file and are the same from the table.
