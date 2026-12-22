# T-1479 · First and last calls of a day

[Result](../../theories/failed/greeting.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. `check.py` needs only the standard library. Download [S02](../../SOURCES.md#s02-pacific-codas) and [S782M](../../SOURCES.md#s782m-mediterranean-dialects) into a folder `D` outside the checkout. `score.py` checks their digests.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
python3 -I experiments/greeting/score.py "$D/S02.csv" "$D/S782M.csv" --planted
python3 -I experiments/greeting/score.py "$D/S02.csv" "$D/S782M.csv" --real
python3 -I experiments/greeting/check.py "$D/S02.csv" "$D/S782M.csv"
python3 -I experiments/greeting/ends.py "$D/S02.csv" "$D/S782M.csv"
```

Add `--typed` to each to leave out calls without a catalogue type (`*-typed.txt`).

Expect 196 and 65 days, G2 at −0.171 with p 0.0106 and G4 at +0.066 with p 0.0004 in the Pacific. With `--typed` G2 is −0.137 with p 0.0452. `results/first/` holds the superseded output, which had lost the 33 days with numbers such as `TON0001`. Each takes under a minute.
