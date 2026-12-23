# T-1685 · Contrast or style between the calls of one clan

[Result](../../theories/current/contrast.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. `check.py` needs only the standard library. Input: [S02](../../SOURCES.md#s02-pacific-codas), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, checked by `score.py`.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
python3 -I experiments/contrast/score.py "$D/S02.csv" --planted
python3 -I experiments/contrast/score.py "$D/S02.csv" --real
python3 -I experiments/contrast/check.py "$D/S02.csv"
python3 -I experiments/contrast/merge.py "$D/S02.csv"
```

`python3 -I experiments/contrast/chains.py "$D/S02.csv"` checks the mixing of the shuffle and gives confidence intervals over clans. It was written in review. Expect a potential scale reduction near 1, x0.880, and x0.70 to x1.10 and x0.82 to x0.95.

The ranges printed by the other programs are shuffle bands and no confidence intervals. Expect x0.88 (0.85 to 0.92) with p 0.0002 on 188 pairs, x0.88 with p 0.0170 in the second program, and x0.96 with p 0.0065 when types closer than 0.40 are joined. `merge.py` was written after the score. Each takes less than half a minute.
