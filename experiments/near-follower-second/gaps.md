# Gaps in the published text

Written after `plan.md` and before `second.py`, before any forecast total, truth, or study of this task. No closed program has been opened.

## 1. Which minute is a forecast, and which minutes enter the median

Needed: the set of forecast rows, because the trial sits on that set and the exact targets are its counts.

Looked in: `experiments/near-follower/plan.md`, section "The near subset"; `experiments/forecast/plan.md`, the added note "What the frozen program does"; `experiments/depth-order/plan.md`, "Rebuild the corrected depth row"; `experiments/recheck-depth-hour-pooling/plan.md`, the circular-median paragraph; `experiments/depth-companion-hour/plan.md`, the second note.

What the text says: a forecast is at minute `m`, from the minutes among `m−2` and `m−1` that have a sideways speed, of the minutes among `m+1` and `m+2` that have one, one minute enough. The companion's median bearing over the track is at least 15 degrees from the target's. Bearings are unrolled. The depth pages say the median follows the corrected circular rule and, for depth, uses minutes with a depth. They do not say whether `m` must be a stored row. The minute index in the three gzip tables has gaps, so the choices are not the same set.

Two families, all six crossed readings, run before either is dropped:

- **M-grid.** Any integer `m` with a non-empty past window and a non-empty future window.
- **M-row.** `m` is a minute index stored for that whale.
- **M-side.** `m` is a minute with a sideways speed.
- **B-side.** The median uses minutes with a sideways speed.
- **B-all.** The median uses every stored minute of the whale.

The unrolled median itself is one reading, the circular-gap rule in the plan. The trial runs only on a reading whose full-set totals are 3,353 and 1,565. A reading that misses them is reported and stopped, as the plan of T-5622 says to stop.

## 2. The expected square of the turned companion

Needed: `E[X²]` for the truth, which is an exact target.

Looked in: `experiments/near-follower/plan.md`, "Truth, for the coverage line" and "The error on each minute".

What the text says: `X = cos · P`, `E[O X] = cos · 0.239072`, and `E[O²] = 0.136914 + 0.239072 + 0.612632 / n_own + v_own`, "and the same way for `X²` and `Y²`", with `v` the nominal measurement variance of that window. The error section says the turned window is multiplied by `cos²`. It does not say whether the three course terms inside `E[X²]` are multiplied by `cos²` as well.

Both readings are run:

- **X2-scaled.** `E[X²] = cos² · (0.136914 + 0.239072 + 0.612632 / n_p) + v_x`, with `v_x` already carrying `cos²`.
- **X2-plain.** `E[X²] = 0.136914 + 0.239072 + 0.612632 / n_p + v_x`.

Coverage uses the reading whose truth matches `trial.txt` to the printed digit on every cell. If both do, coverage uses X2-scaled. If neither does, both coverages are reported and both exact comparisons are failed.

## 3. Check 2 is not formed from the text

Needed, if it were in scope: `check 2 world full 5.5773 short 5.5537` and `check 2 no-error ... formula 5.4067`.

Looked in: `experiments/near-follower/plan.md`, "Known-answer checks", item 2; `experiments/true-gap/plan.md`, "The score", item 2, and `experiments/true-gap/world.txt`.

What the text says: a copy of `world()` for the sideways speed, 200 studies, `default_rng(3)`, `V` equal to half the critical squared error at which a fifth falls to 3.9, and normal draws at scales `0.8`, `0.3`, `0.4`, and `0.1` times the weighted root-mean-square of the companion. The no-error line uses the same "three normal lines" with `default_rng(11)` and no measurement error. The lines themselves, the refit, and the shortcut are not written out. `world.txt` prints 5.58 and 5.55 only.

Left out. Not a reason to open a program.

## 4. When the unrolled median is used

Added 2 January 2027, before any forecast total of this task. The program file was still uncommitted. No closed program has been opened.

Needed: the track median that decides the 15° screen.

Looked in: `experiments/near-follower-second/plan.md`, "Unrolled median"; `experiments/depth-order/plan.md`, "Rebuild the corrected depth row"; `experiments/recheck-depth-hour-pooling/plan.md`, the paragraph that cites the corrected circular rule. `experiments/forecast/forecast.py` was not opened.

What the text says: the depth-order plan unrolls only "If the span exceeds 180°". The recheck plan unrolls only "Where the range of bearings is greater than 180°", then cuts at the first largest circular gap, wrap considered last. The restatement in this task's plan omitted that condition and always unrolled. "Span" and "range" are not given a formula. The reading used here is the ordinary range of the stored degrees.

Both readings are run before either is dropped:

- **C-always.** Unrolled cut on every track.
- **C-range.** Ordinary median of the stored degrees, unless `max − min > 180`, in which case the unrolled cut.

A geometry is used for the trial only when its full totals and its near counts match the published numbers. If none do, the trial is not run.

## What the run selected

Recorded after the count and the trial. No rule was changed after a count was seen. No closed program was opened.

- **Minute and median set.** Only `M-grid` with `B-side` has the full totals 3,353 and 1,565 and the near counts in `count.txt`. `M-row` gives 3,319 test forecasts. `M-side` gives 3,233. `B-all` gives 3,350. The other ten geometries are in [count.txt](count.txt) and were not used for the trial.
- **Expected square.** `X2-scaled` matches all 24 printed truths. `X2-plain` matches none. Coverage uses `X2-scaled`.
- **Median condition.** `C-always` and `C-range` produced the same 4,918 forecast rows. One trial was run, on `C-always`. The output says the other geometry is the same rows.
- **Check 2.** Still left out.
