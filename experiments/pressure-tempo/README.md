# T-1339 · Call length and depth

[Result](../../theories/current/pressure-tempo.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Place the [S19A](../../SOURCES.md#s19a-retagged-deployment) table and the 23 [S06](../../SOURCES.md#s06-depth-and-posture) tag files in a folder `D` outside the checkout. [Chorus before a dive](../README.md#chorus-before-a-dive) has the download commands.

```sh
python3 -I experiments/pressure-tempo/score.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/pressure-tempo/check.py "$D/retagged/codas.csv" "$D/S06"
```

Expect 973 calls in 23 strata, a mean slope of +0.0253 with p 0.6025 on 12 dates, and a squared error change of +1.95%. The second program removes 102 rows, both copies of 51 codas credited to two wearers, and prints a mean tau of -0.0125 and p 0.8958. Each takes a few seconds.
