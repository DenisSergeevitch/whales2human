# Four-second turn audit

[T-3401 result](../../theories/failed/visible-turn69.md) · [Plan and definitions](plan.md) · [Input digests](inputs.sha256)

From the repository root run `python3 -I experiments/turn-window/check.py` with standard Python. This recomputes 24 pooled errors from the two rounded group means in [scores.csv](scores.csv), checks the [rotation grid](rotations.csv) and reports combined minus visual error. Expected differences in order: +0.00681, -0.00137, -0.00510, +0.00467 and 37 of 51 other alignments no worse. The group sizes for the two single raters are 17 plus 5 and 15 plus 6. This public check verifies summary arithmetic only.

## Scope of replay

The original run used SciPy BFGS. Codex reran the local audio extraction and scoring and matched all five generated tables byte for byte. [refit.py](refit.py) independently solves the logistic fits by Newton updates with explicit pseudo-observations. It matched all 24 original pooled scores within 0.000006 and the rotation count. It reuses the same visual judgments and peak detector. No independent reproduction of the observations.

For a custodian with permitted inputs, `python3 -I experiments/turn-window/refit.py SHEETS MEDIA` checks the audio features and prints the refit. Omit MEDIA to refit existing features only. Python 3.14.3, NumPy 2.4.2, SciPy 1.17.1 and FFmpeg 8.1.2 used locally. MEDIA holds the audio inputs under the names in the digest list. SHEETS contains two UTF-8 CSVs with one row per anchor in the plan:

* episodes69.csv has id (D plus anchor seconds or M plus scene number), A, B, overlap, judge1, judge2 (each 0, 1 or ?), flag (roles for disputed roles, otherwise empty or weak).
* audio69.csv has id, source (audio basename), time (anchor on that clock in seconds to six decimals), n25, last25, n80, last80 (whole-window and last-second counts by spacing). D uses main.mp4. For M use the three WAVs in time order. Clip aliases 1 to 9 follow the original scene numbers. Alignment maximized absolute normalized cross-correlation of channel zero at 48 kHz, bandpass 3 to 16 kHz. Within-clip checks differed by up to one 48 kHz sample. This does not bound image lag.

The local sheets, original media and rendered video annotations are excluded. [S130](../../SOURCES.md#s130-mauritius-sparring) has unresolved video reuse terms as noted in [#2717](../../theories/current/mauritius-optical-coverage.md). [S3401D](../../SOURCES.md#s3401d-dominica-surface-video) is a compressed public upload with no separate licence verified. Only original methods, input fingerprints and aggregate model diagnostics are supplied. Without the private sheets a reader cannot reconstruct the exact ratings from this PR. No new download or redistribution is requested.
