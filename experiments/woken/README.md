# T-1493 · A silent listener after a call that breaks the silence

[Result](../../theories/current/woken.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Inputs: the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture).

```sh
python3 -I experiments/woken/score.py "$D/retagged/codas.csv" "$D/S06" --planted
python3 -I experiments/woken/score.py "$D/retagged/codas.csv" "$D/S06" --real
python3 -I experiments/woken/check.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/woken/course.py "$D/retagged/codas.csv" "$D/S06"
```

Expect +6.3 rank points with p 0.2037 for 34 starts, +29.3 for 25 starts with a reply, and × 1.27 in the second program. `results/first/` holds the superseded output, in which a coda still in progress did not break a silence. `course.py` was written after the score. Each takes a few seconds.
