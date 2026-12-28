# T-3397 · Reproduce the next-gap forecast

[Plan and decision rule](plan.md) · [Audio and day labels](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) · [#3397](https://github.com/DenisSergeevitch/whales2human/pull/3397)

## Check the primary comparison offline

Run from the repository root with Python 3.11+ and NumPy.

```sh
python3 -I experiments/next-gap-trend/replay.py
```

[Daily totals](dates.csv) include all selected dates, even those with no
forecast. After the file, peak and quartet counts come four sequential
exclusions. Of the remaining cases, `missing` counts those with no mark
through 1.3 s and `separate` counts the subset kept for the overlap check.
The four rule columns sum capped absolute errors in milliseconds.
The final four count errors ≤20 ms. Sum within UTC ISO week, subtract
trend error from last-gap error and divide by that week's case count.
Average those differences over weeks with cases.

## Rebuild every decision from audio

Use an external scratch directory with 4 GiB free. Tested with Python
3.12.13, NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.14.0 and libsndfile 1.2.2.
The partial FLAC files contain more audio than the two minutes decoded.
Their headers describe the full source files. No stitching or resampling.

```sh
E=experiments/next-gap-trend
D=$(mktemp -d)
python3 -I "$E/fetch.py" "$D" > "$D/hashes"
diff "$E/prefixes.sha256" "$D/hashes"
python3 -I "$E/score.py" "$D"
diff "$E/dates.csv" "$D/dates.csv"
python3 -I "$E/check.py" "$D"
```

The [fixed inputs](inputs.csv) are sufficient. The scorer verifies each
prefix against its SHA-256 and checks for duplicate decoded sound. No
manual decisions. In `$D/cases.csv`, a through d and next_frame are zero-based
2 ms frames in the named file. Blank next_frame means no qualifying return
by the deadline. The last four fields give errors in ms for extension,
persistence, median and reversal. The scorer prints both directions and
the nonoverlapping subset separately. The checker decodes integer PCM,
projects onto sines and cosines, uses the local second-highest level to
test uniqueness, and independently rebuilds every case and daily count.
It also cuts the sound at the first decision of each contributing file.

## Audit the split

Use the [plan](plan.md) and [#3377 lists](https://github.com/AlexandrYZ/whales2human/tree/339795d23c78f954a7c69019f5261c5ecc4df964/experiments/fade-warning).
The JASCO 2026 daily labels in the NOAA bucket `noaa-passive-bioacoustic`
are under `jasco/products/detections/jasco-esrf/stnN/jasco_esrf_mammal_detections_stnN/data/ESRF_stnN_SpermWhale_Presence.csv`.
Replace N throughout with 6 (generation 1791566333402139) or 4
(1791567773666379). The archive paths for audio are in [fetch.py](fetch.py).
Recorder numbers recur later in other projects, including [AEON](../../SOURCES.md#s-aeon-aeon-recordings).
Those later deployments do not cover these dates.

JASCO Applied Sciences collected the recordings for the Environmental
Studies Research Fund and supplied the daily labels. NOAA NCEI hosts
the [sound](https://doi.org/10.25921/sbnr-8505) and
[detections](https://doi.org/10.25921/34f1-fh74). Accessed 26 December
2026. NCEI requests citation and gives no warranty. Only derived summaries,
code and input identifiers are included. The downloader, 9 dB detector and
independent peak check adapt @AlexandrYZ's [#3377 code](https://github.com/AlexandrYZ/whales2human/tree/339795d23c78f954a7c69019f5261c5ecc4df964/experiments/fade-warning).

## Expected checks

```text
AMAR370  1260 forecasts in 27 weeks  gain -7.065 ms  95% [-10.810, -4.219]
AMAR511  3633 forecasts in 26 weeks  gain -6.712 ms  95% [-7.840, -5.606]
```

Both diffs should be empty. The [independent recount](check.py) matched
all 4,893 cases and every daily row. Truncation preserved the detections
through the first decision in all 463 contributing files. This checks
the calculation on the same recordings. The two deployments provide
the separate observations. See the [verdict and counterexample](../../theories/failed/next-gap-trend.md).
