# T-1406 · One-sided listening

[Result](../../theories/failed/which-ear.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Place the [S19A](../../SOURCES.md#s19a-retagged-deployment) table and the 23 [S06](../../SOURCES.md#s06-depth-and-posture) tag files in a folder `D` outside the checkout. [Chorus before a dive](../README.md#chorus-before-a-dive) has the download commands.

```sh
python3 -I experiments/which-ear/score.py "$D/retagged/codas.csv" "$D/S06" --planted
python3 -I experiments/which-ear/score.py "$D/retagged/codas.csv" "$D/S06" --real
python3 -I experiments/which-ear/check.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/which-ear/moment.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/which-ear/under.py "$D/retagged/codas.csv" "$D/S06"
```

Expect a roll of −0.28 degrees with p 0.6731, a turn of −1.53 with p 0.2297 and E3 at 1.075 against 0.777. `under.py` leaves out the surface and gives E3 at 0.609 against 0.768. Each takes a few seconds.
