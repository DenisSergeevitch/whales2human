# Four-second turn audit

[T-3401 result](../../theories/failed/visible-turn69.md) · [Plan and definitions](plan.md) · [Input digests](inputs.sha256)

From the repository root run `python3 -I experiments/turn-window/check.py` with standard Python. This recomputes 24 pooled errors from the two rounded group means in [scores.csv](scores.csv), checks the [rotation grid](rotations.csv) and reports combined minus visual error. Expected differences in order: +0.00681, -0.00137, -0.00510, +0.00467 and 37 of 51 other alignments no worse. The group sizes for the two single raters are 17 plus 5 and 15 plus 6. This public check verifies summary arithmetic only.

## Refit from all 35 anchors

Run `python3 -I experiments/turn-window/refit.py` with NumPy and SciPy.
No download or media access is required. [anchors.csv](anchors.csv) gives
our own derived observations, including the 18 excluded windows.
Read the fields as text before converting numbers.

* D identifiers give upload seconds. M identifiers give clip numbers, each at video second 4. The source and time fields specify the audio file and seconds on its clock.
* A and B indicate prior motion, overlap describes the silhouettes at the anchor. judge1 and judge2 rate a new turn by B within four seconds. Values are 1 for yes, 0 for no and ? for unknown. These are Codex ratings of silent frames. No independent human validation.
* The flag records disputed roles or weak evidence. The primary decision checks roles first (7), unknown outcome next (10), then definite disagreement (1). Weak predictors remain in the main fit. See the [plan](plan.md) for all four selection rules.
* The rotation index starts at zero within each group after primary exclusions. Sort by source and numeric time. A shift of one sends the last audio feature pair to the first retained row. Empty indices are excluded from rotations.
* n25 and n80 count received peaks in three seconds at each minimum spacing in milliseconds. last25 and last80 count the subset in the final second.

The script derives inclusion and order again, trains on one recording group and scores the other in both directions. It checks all 24 sets of pooled and group losses against [scores.csv](scores.csv) and all 52 alignments against [rotations.csv](rotations.csv). Expect 13 D and 4 M windows with two turns each. Visual and combined pooled scores are 0.2571621 and 0.2639716. Four misses, five false alarms, 37 of 51 other shifts no worse.

The original SciPy BFGS run and this Newton fit use the same observations. On replay the original five output tables matched byte for byte. Newton checks absolute errors within 0.000006 for five-decimal scores and 0.000002 for six-decimal rotations. These are numerical tolerances selected after comparing solvers. The largest rotation discrepancy was about 0.00000135.

## Optional input verification

With authorized local copies, append SHEETS to compare the shared fields of
episodes69.csv and audio69.csv, then optionally MEDIA to recompute peak
counts from the files listed in [inputs.sha256](inputs.sha256).
Media access is needed to reassess the observations. See the credits and
reuse limits for [S130](../../SOURCES.md#s130-mauritius-sparring) and
[S3401D](../../SOURCES.md#s3401d-dominica-surface-video).
No footage, waveforms or third-party labels are included.
