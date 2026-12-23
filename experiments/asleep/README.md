# T-1621 · Rest in step

[Result](../../theories/current/asleep.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Inputs outside the checkout: a folder `S06` with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture), with `sw15_090cprh10.mat` (SHA-256 `a28ceb5e6a74977a6224539609979a07b6601ec4ddf6204dbc74b00ec0311da0`) for `--third`, and the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment) for `more.py`.

| Command | What it gives | Expect |
| --- | --- | --- |
| `python3 -I experiments/asleep/score.py "$D/S06" --seen` | the two dates that gave the idea, and the third pair | in step 10 of 10, 8 of 10, 0 of 6 |
| `python3 -I experiments/asleep/score.py "$D/S06" --third` | the planned test on sw090c | no answer, no rest dives |
| `python3 -I experiments/asleep/check.py "$D/S06"` | second program, other sensor, how closely one start tells the other | 4 s against 90 and 84 s |
| `python3 -I experiments/asleep/stir.py "$D/S06" --planted` and `--real` | second plan: stirring and waking | +2.1 points, p 0.4393. 29 s against 135 s |
| `python3 -I experiments/asleep/stir_check.py "$D/S06"` | second program for stirring | +0.081, and p 0.2857 without slow change |
| `python3 -I experiments/asleep/more.py "$D/S06" "$D/S19A.csv"` | after the scores: other dives and listed calls | deep dives in step 4 of 6 and 0 of 2 |
| `python3 -I experiments/asleep/recheck.py "$D/S06" "$D/S19A.csv"` | asked for in review: waking pair by pair, the clock of 10 April an hour off, the dropped fifth rest | 3% and 25% of orders, 2 and 1 matches an hour off |

Each takes a few seconds, the planted sets half a minute. `results/first/` holds the output with the wrong clock of 078b. `rest.py` holds the definition of a rest dive.
