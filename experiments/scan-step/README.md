# T-1894 · Does a hunting sperm whale turn by an even step from click to click?

[Result](../../theories/current/scan-step.md) · [Plan](plan.md) · [Second plan](plan-2.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas and SciPy, Matplotlib for the figure. Inputs: `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture) in two folders. Each program takes one to two minutes.

```sh
E=experiments/scan-step
python3 -I $E/score.py clall.txt S06 S06_NEW --real          # first plan, also --count --planted
python3 -I $E/check.py clall.txt S06 S06_NEW                 # second program, any direction
python3 -I $E/attack.py clall.txt S06 S06_NEW                # roll, strokes, parts of the turn, far from buzzes
python3 -I $E/sideways.py clall.txt S06 S06_NEW              # sideways, and up and down, 20 tags
python3 -I $E/sideways.py clall.txt S06 S06_NEW --held       # second plan, three tags
python3 -I $E/check_side.py clall.txt S06 S06_NEW            # second program, sideways
python3 -I $E/match.py clall.txt S06 S06_NEW                 # like tilt and depth side by side
python3 -I $E/robust.py clall.txt S06 S06_NEW                # other settings, size of the step
python3 -I $E/scan_or_gaze.py clall.txt S06 S06_NEW         # one way or to and fro, quick and slow changes
python3 -I $E/figure.py clall.txt S06 S06_NEW step.png
```

Expect −0.45 in the first plan (p .002), −0.94 sideways, and −0.57 on the three tags of the second plan (p .0033).
