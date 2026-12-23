# T-1699 · A map of dialects inside clans

[Result](../../theories/failed/dialect-map.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and pandas. Tested on 3.14.11, 2.5.5 and 3.1.2. `check.py` needs only the standard library. Input: [S02](../../SOURCES.md#s02-pacific-codas), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, checked by `score.py`.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
python3 -I experiments/dialect-map/score.py "$D/S02.csv" --planted
python3 -I experiments/dialect-map/score.py "$D/S02.csv" --real
python3 -I experiments/dialect-map/check.py "$D/S02.csv"
```

Expect +29% with p 0.1604 for form and +10% with p 0.0320 for choice, and p 0.2245 and 0.5730 in the second program. Each takes less than half a minute.

`python3 -I experiments/dialect-map/check_power.py "$D/S02.csv"` was written in review. It shows what the second program can find: a rise of 10% in choice in 34% of tries, 20% in 77%. It also lists the 46 sites by clan.
