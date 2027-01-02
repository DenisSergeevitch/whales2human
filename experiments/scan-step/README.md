# T-1894 · Does a hunting sperm whale turn by an even step from click to click?

[Result](../../theories/current/scan-step.md) · [Plan](plan.md) · [Second plan](plan-2.md) · [Saved output](results/)

The [adjacent-click audit in #2282](results/adjacent-step.md) is an exploratory follow-up under [plan 3](plan-3.md), not a new sample. It checks exact S429C/S06 pins, uses the 18-tag roster defined there, reproduces the original sideways slope comparator, and independently recounts adjacent-click dispersion and the two phase controls.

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

**Which clicks for `sw16_134a`.** In `clall.txt` this name is a male off Norway. The whale of Dominica is `sw16_134ad`. Since 2026-12-23 the results are made from a list with the right one:

```sh
grep -v '"sw16_134a"' clall.txt | sed 's/"sw16_134ad"/"sw16_134a"/' > clall_dominica.txt
```

With `clall_dominica.txt` in place of `clall.txt` expect −0.51 in the first plan (p .002), −0.99 sideways (with the old list −0.45 and −0.94), and −0.57 on the three tags of the second plan (p .0033).

For the T-1894 follow-up in #2282, place the pinned `clall.txt` and all 22 staged v2 `.mat` inputs in the indicated paths. The scripts verify the click-table digest and each of the 18 retained S06 files; the plan records four pre-excluded records and two tags below the unchanged 40-window threshold.

```sh
python3 -I experiments/scan-step/adjacent_step.py "$D/clall.txt" "$D/S06"
python3 -I experiments/scan-step/adjacent_step_check.py "$D/clall.txt" "$D/S06"
```

The expected summaries are **16 tags, 12 deployment groups, 2,223 paired windows, 84,285 adjacent intervals**, `D = +0.065573` (date-bootstrap 95% `+0.055927` to `+0.075120`), residual correlation `+0.917004`, `p = .0010` for each phase control, and subset mean sideways slope `−1.048530` (negative on 16/16). Both replays give the full null range `−0.124589 to +0.038669` for the planned `log(A)` rotation and `−0.129139 to +0.032203` for the original residual rotation (plan deviation). See the [full aggregate result](results/adjacent-step.md).

After independent review, `posthoc_diagnostics.py` checks alternate aggregations and explicitly defined clock/roster sensitivities. It uses the same filter, sample rules and nuisance adjustment. Its printed null summarizes the original residual rotation.

```sh
python3 -X utf8 -I experiments/scan-step/posthoc_diagnostics.py "$D/clall.txt" "$D/S06"
python3 -X utf8 -I experiments/scan-step/posthoc_diagnostics.py "$D/clall.txt" "$D/S06" --expanded "$D/S06-extra"
python3 -X utf8 -I experiments/scan-step/posthoc_diagnostics.py "$D/clall.txt" "$D/S06" --clock-091a
```

The first command reproduces the primary D/r/slope and gives mean-increment D `+0.002105` (95% `−0.002906` to `+0.006552`, r `.987586`), mean-pair-rate D `+0.001663` (95% `−0.004913` to `+0.006712`, r `.991797`), and left-edge median-grid D `+0.064354`, r `.923453`. The optional expanded roster verifies three added files against `called-off-dives.sha256` and gives 19 tags (2,583 windows, D +0.062516, r +0.916681). The clock flag applies −11.23 s after 6,432 s to `sw15_091a` and sorts its click times. These are post hoc checks, not a change to the frozen decision.

An optional [Dominica alias check](results/adjacent-step.md#dominica-134ad-alias-sensitivity) joins S429C `sw16_134ad` to the pinned S06 `sw16_134aprh13.mat` after verifying pressure fit and attachment coverage. Expect 20 tags, 2,652 windows, slope −0.987459 (19/20 negative), D +0.061416 and r +0.916484.

```sh
python3 -I -X utf8 experiments/scan-step/posthoc_134ad.py "$D/clall.txt" "$D/S06" "$D/S06-extra"
```
