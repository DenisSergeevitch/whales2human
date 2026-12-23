# T-687 · A change in search-click pace and the other tag's movement

[Result](../../theories/failed/search-effort.md) · [Plan](plan.md) · [S687C](../../SOURCES.md#s687c-search-clicks) · [S06](../../SOURCES.md#s06-depth-and-posture)

## Replay without Mendeley

Start in the checkout root with a POSIX shell, Python 3.11+ (tested
with 3.13.14) and curl with `--retry-all-errors`. Only the original
[click table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
is needed externally, about 400 MiB. If you have it already, place
`clall.txt` in the external directory `$D` before running `fetch.py`. The [downloader](fetch.py)
uses the authors' supplement as text and skips verified files.
Keep inputs and per-forecast outputs outside the checkout.

```sh
D=$(mktemp -d)
X=experiments/search-effort
python3 -m venv "$D/env"
PY="$D/env/bin/python"
"$PY" -m pip install numpy==2.4.6 scipy==1.17.1
"$PY" -I "$X/test.py"
"$PY" -I "$X/fetch.py" "$D" --clicks-only
"$PY" -I "$X/replay.py" "$D"
```

Expect five synthetic tests and the following mean squared errors.
A rotation counts when its gain equals or exceeds the observed gain.

| Run | Forecasts | Context | Add A's change | Rotations |
| --- | ---: | ---: | ---: | ---: |
| Original, four dates | 5,726 | .18017968 | .18024424 | 737/999 |
| Original, April 1 | 1,308 | .18587613 | .18586284 | — |
| Corrected, four dates | 5,738 | .17999276 | .18007115 | 777/999 |
| Corrected, April 1 | 1,308 | .16242935 | .16238621 | — |

[replay.py](replay.py) verifies the [click file](inputs.sha256)
and [uncompressed CSV](motion.sha256), rebuilds the click histories,
vetoes and grid, and refits the models from [motion summaries](motion.csv.gz).
It also refits after deleting each date and planting the effect.
The four exports are `original-dev.csv`, `original-april.csv`,
`corrected-dev.csv` and `corrected-april.csv` under `$D`. This route
takes the sensor measurements as given. Rebuilding them, checking
listed click depths or trying different windows requires the originals.

### What the summary contains

[S06 v2](../../SOURCES.md#s06-depth-and-posture), *The active space of
sperm whale codas*, Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille
Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen
([Mendeley Data, 2024](https://doi.org/10.17632/msvscjgtfp.2)).
The derived CSV is shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We selected the union of sensor endpoints needed after the acoustic
screens on either clock. For issue sample i these are i−250, i−150,
i−50, i and i+100. Deduplicate by tag and native zero-based 10 Hz tick.
`stop` is the exclusive end after any release cut. Store endpoint depth
and pitch in source units, log population SD of acceleration magnitude
for the 100 samples through each tick, and the 50-sample value at
issue ticks only. Round to ten decimal places. All 22,026 rows are
sensor summaries, including 1,706 for 061c. The click table, individual
click times and fitted predictions are absent. This command extracts 061c alone.

```sh
gzip -dc "$X/motion.csv.gz" | awk -F, 'NR == 1 || $1 == "sw15_061c"' > "$D/061c.csv"
```

## From the original sensors

Continue with the same environment. Allow about 1 GB for all inputs.
If the archive blocks automated retrieval, use verified copies from
the [v2 release](https://doi.org/10.17632/msvscjgtfp.2) with the
[names and hashes](inputs.sha256) shown. No manual annotation.

```sh
"$PY" -I "$X/fetch.py" "$D"
"$PY" -I "$X/replay.py" "$D" --derive
gzip -dc "$X/motion.csv.gz" | cmp - "$D/motion.csv"
"$PY" -I "$X/score.py" "$D" --rows "$D/dev.csv"
"$PY" -I "$X/score.py" "$D" --april --rows "$D/april.csv"
"$PY" -I "$X/score.py" "$D" --corrected --rows "$D/dev2.csv"
"$PY" -I "$X/score.py" "$D" --corrected --april --rows "$D/april2.csv"
"$PY" -I "$X/check.py" "$D" "$D/dev.csv" "$D/april.csv"
"$PY" -I "$X/check.py" "$D" "$D/dev2.csv" "$D/april2.csv" --corrected
"$PY" -I "$X/summary.py" "$D/dev.csv" "$D/april.csv" "$D/dev2.csv" "$D/april2.csv"
```

[check.py](check.py) uses a separate gap scan, integer timing,
augmented least squares and an explicit intercept. Expect 7,034
original and 7,046 corrected rows matching within 1e−8 on keys, A's
cue, target and all five forecasts. We also ran it on the two pairs
of CSVs from the summary replay with the same result. It checks the
primary comparisons only. [summary.py](summary.py) reports timing
contrasts, examples, block deletions and the best hindsight multiplier.
For that last check regress the context residual on the fitted adjustment
with equal date weights and no intercept, truncating a negative slope at zero.

Each local row identifies B, day of year, issue second on the first tag
and the lines ending the last **regular** interval on each tag (header
= 1). A later irregular mark is allowed. The two rows for the example
ending on line 2275042 include a later mark, line 2275043. `cue` and
`self_cue` are log gap ratios on A and B. `before` is the prior change
between two consecutive 10 s blocks ending 10 s before the cue cutoff.
`target` and all forecasts are in log activity units. `repeat` carries
B's activity forward. `own` uses B alone. `no_self` uses both histories
without either pace change. `context` adds B's change and `plus` adds
A's as well. Negative `gain` means higher squared error with A's change.

## Coverage and alignment

Each ten-second grid instant contributes up to two directed forecasts.
The table uses the original clocks. Apply exclusions from left to right.
Possible copies take priority over gaps ≤5 ms, then inadequate or stale regular clicks. After those
screens all retained candidates were deep enough, had valid histories
and had complete, finite, variable follow-up. No ties in error.

| Date code | Grid × directions | Possible copy | ≤5 ms | Inadequate | Scored | Distinct times |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 119ab | 6,300 | 198 | 0 | 4,942 | 1,160 | 580 |
| 061bc | 4,580 | 152 | 0 | 3,116 | 1,312 | 656 |
| 078ac | 6,608 | 160 | 0 | 4,816 | 1,632 | 816 |
| 090ab | 6,480 | 136 | 4 | 4,718 | 1,622 | 811 |
| Development | 23,968 | 646 | 4 | 17,592 | 5,726 | 2,863 |
| 091ab separately | 7,118 | 152 | 0 | 5,658 | 1,308 | 654 |

There were 221,688 unique within-tag marks in development and 50,241
on April 1. The selected A histories use 210,848 and 44,246 regular
intervals counting reuse across overlapping histories. Adjacent forecasts
for B use distinct future samples. Neither multiple clicks, both directions
nor the repeated forecasts are independent encounters.

With the [clock correction](plan.md#replay-after-review-2026-12-22),
discard 16 directed opportunities spanning the gap on each of 078 and 091 before
other screens. For 078, 148 possible copies and 4,800 inadequate
histories leave 1,644 forecasts at 822 times. Four dates now have
634 possible copies, four close gaps, 17,576 inadequate histories,
5,738 scored rows and 211,366 regular intervals. For 091, 152 possible
copies and 5,642 inadequate histories leave the same 1,308 keys.
No other exclusions or lost follow-up on either clock.

Use the [published offsets](plan.md#make-the-decision) without fitting
to movement. The check of click depth against the preceding or simultaneous
pressure sample gave median absolute differences of 0.04–0.83 m per tag.
This checks indexing only. The listed depths may themselves use
the uncorrected pressure index, as on [091a](../../theories/current/coda-clock.md).
At the nominal alignment each pair had a depth difference of at least 372 m at some retained cutoff,
supporting separate animals. Clocks based on shared marks may absorb
travel time, especially with moving animals. The copy veto uses the later
end of the two matching runs, including only matches completed by cutoff.
The marks alone cannot rule out echoes, clicks assigned to the wrong
tag or missed clicks. A coverage gap never counts as silence.
