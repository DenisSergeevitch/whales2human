# Recheck a gap with a third buoy

[Plan](plan.md) · [first revision](https://github.com/Serouce/whales2human/blob/b9c07d46e2a6c30d63d5cf1bccf731938fa43e5f/experiments/third-buoy/plan.md)
· [pre-score path check](https://github.com/Serouce/whales2human/commit/3a1bdc426a30eb068ea7aac2c6da7534bb5b0735)
· [parent test at Blake](https://github.com/DenisSergeevitch/whales2human/pull/4624)

A pair consists of a recorder with a five-mark sequence and a recorder
with the same four surrounding marks. The latter might have a detector
gap in between. Predict where to look on that second recorder. Only after
fixing the result, ask whether a third recorder with matching flanks put a
mark there. D takes that third role every time. The two other roles range
over A, B and C.

## Recount without downloading recordings

Run from the repository root using Python 3.10+ with NumPy and SciPy.
The score command needs only NumPy. Reference run on Python 3.12.10,
NumPy 2.5.3, SciPy 1.18.1, one BLAS thread. Keep assertions enabled.

```sh
python -I experiments/third-buoy/score.py
python -I experiments/third-buoy/visible.py
python -I experiments/third-buoy/separation.py
python -I experiments/third-buoy/test.py
```

The first three commands use these small tables and the [existing buoy
tracks](../s09-wideband-rows/README.md). Expect 38/41 vs 23 at best,
two tied D comparisons in gaps, 50/53 vs 11 joint matches on visible
middles and two flagged visible links to one D mark. The last command
creates a weak pulse with known delays, moves the D mark against the
prediction, removes it, then supplies two competing D brackets.

* [pairs.csv](pairs.csv) counts six directions per date. Anchors and
  trains repeat for the two targets. `unique` precedes collapsing witnesses.
  `duplicate` counts excluded links, including visible and crowded ones.
  `seen_*` counts waveform hits among retained visible cases, `time_*`
  counts predictions within 64 samples of their mark.
* [gaps.csv](gaps.csv) includes misses. Filter `keep=1` for the main
  count. Times are samples at 16 kHz from the slice start. For example,
  the projected peak in seconds from the start of the HDF5 recording
  is `start + (at_q + offset)/16000`. Unprefixed method columns are
  binary hits. `power`, `min_corr`, `top` and `veto` describe the q
  probe. Displayed powers and correlations are rounded after scoring.
  `below` means no sample passed the detector energy gate, `clear` no
  ordinary mark in any direction near the four primary predictions.
  `shifted` and `short` are ordinary marks near q under the two detector
  changes.
* [third.csv](third.csv) counts D links per target and date.
  [matches.csv](matches.csv) joins to a retained gap on date, target,
  a and b. `offers` counts candidate D brackets. Missing, ambiguous,
  zero, single and crowded are separate outcomes. Only a single ordinary
  D mark supplies `m` and its projection `r`. Blanks are unavailable.
  In the D summary `q` means timing agreement with r, `peak` agreement
  of the selected target peak, `both` their intersection.

* [visible.csv](visible.csv) and [visible-d.csv](visible-d.csv) are
  the separate positive control added after the gap analysis. They
  include every retained visible case and all D coverage counts.
  Joint agreement requires the predicted time within 64 samples of
  both `observed` and `r`. The case and D-link reconstructions by
  independent routines must match before the files are written.

## Replay from the recordings

Use an empty cache **outside** the checkout. Replace CACHE throughout.
No manual selection. The commands leave all intermediate traces there.

```sh
python -I experiments/third-buoy/audio.py CACHE
python -I experiments/third-buoy/run.py CACHE pairs
python -I experiments/third-buoy/check.py CACHE pairs CACHE
python -I experiments/third-buoy/score.py CACHE pairs
python -I experiments/third-buoy/run.py CACHE third
python -I experiments/third-buoy/check.py CACHE third CACHE
python -I experiments/third-buoy/score.py CACHE
python -I experiments/third-buoy/visible.py CACHE experiments/third-buoy
python -I experiments/third-buoy/separation.py CACHE
```

The first command checks the archive catalogue and [code inputs](inputs.sha256)
and records the panel in CACHE. For missing arrays it fetches and checks
the original samples and converts them. It verifies the converted samples
on every run. See [slices.csv](slices.csv) for file start offsets, official
whole-file hashes and both sample hashes.
`raw` covers Top, A, B, C at 100 kHz in Pa. `converted` covers A, B, C,
Top at 16 kHz scaled by 1/512. Both hash contiguous little-endian float32
rows without a file header. A different floating-point build may fail
the converted hash. Keep that as a separate version. The reader caches
compressed byte ranges and resumes missing ones. It checks the HDF5
format used by these recordings only. A full local HDF5 reader can
independently slice `/recorders/Rec-{device}/channels/Tetra-{channel}`
at `[100000*start:100000*(start+240)]`.

The pair command reads only A, B and C samples. The third command uses
only D samples and the retained flanks. The independent check shares
the converted audio and the ordinary detector. It rebuilds each cone
and link with sorted lists, uses rational timing, direct interpolation
and explicit windows for seven searches on every gap view, then checks
D uniqueness, marks and projected times separately. It cannot exclude
a common flaw in the detector.

### What was checked

For the main panel the byte-range cache was 10.80 GB for audio and
the converted arrays 2.70 GB. Allow extra working space. We compared
all 44 unconverted matrices with native HDF5 1.14.6 reading the same
file sections, including the additional side channels. All matched.
The [earlier hashes](../s09-wideband-slices.sha256) cover seven channels
per date. The other nine are newly pinned here. The positive-multiple
Fletcher32 case described in the plan also appeared in the Jan 11
Rec-B Tetra-A channel at second 804. Both affected matrices passed the
corrected check and the native reader. The number of ranges can depend
on how a reader groups the chunks.

For a time-grid check we also directly evaluated the centered resampling
filter at 20 output indices per channel. For j from −250 to 250 take
sinc(j/25) (normalized sinc) times a 501-point Kaiser window with beta 5,
scaled to sum to four. At output m use coefficient j = 25m − 4n for input
n, with zeros outside the slice. Check four consecutive m starting at
0, 15998, 943163, 1920000 and 3839996. All 3,520 scaled float32 values
matched, including both ends. This checks the sample grid.

We also ran the original Blake links and probe code at the pinned
revision, supplying the new array scale, origin zero and stop at 232 s.
All ordered gap predictions and hits and the aggregate visible checks
matched. These are implementation checks on the same recordings.

After the [pair lock](https://github.com/Serouce/whales2human/commit/dd91545e7078b77f7fb5f8f43a795b0ebc0da0cd),
the first D run used a fresh cache containing D arrays and a reduced
`gaps.csv`. Keep just rows with keep=1 and columns
`date,target,p,a,b,n,keep` in that order. With ASCII and LF the SHA-256
is `47bda93ef13680fdd4c5ca6931b7dc333b86577efa086996f5523ff9b6b75683`.
The normal command then reproduced both D output tables byte for byte.

### Recheck the Dec 19 counterexample

Without arguments `separation.py` uses the existing rounded tracks.
With CACHE it also gets the original positions for Dec 19 and checks
them against the rounded values. [tracks.csv](tracks.csv) gives
absolute byte offsets of sample `start` on each contiguous HDF5
`/recorders/Rec-{device}/track/{x,y,z}` vector, dataset file offset
plus 8 × start. SHA-256 covers x, y, z in order as 3 × 240 little-endian
float64, no header. The full values match all 2,880 coordinates to
the stated rounding. The independently read Dec 19 tracks also
reproduce the #2110 tracks.npz hash in B, C, A, D order with Unix ZIP
metadata. Windows sets the ZIP creator OS byte to 0 instead of 3 in
each of 12 central directory entries. Normalizing these bytes alone
resolved the initial archive hash difference. No coordinates are changed.

Each printed path count lists cases checked, cases over the nominal
limit, and cases over the 20 m allowance. The last restriction uses
only flanks. See also @meowfield's geometry screen in
[the earlier Norway study](../s09_3of4_pace.py).

## Separate replay of the fixed supplement

Use **another** empty directory EXTRA outside the checkout. The first
240 seconds of the first listed full segment on each of eight dates
come from [#1469](../s09-3of4-pace-slices.tsv). They share no seconds
with the first panel. Dec 24 and 29 and Jan 2, 4, 8 and 11 share
dates with it. Dec 7 starts at 08:25 UTC and ends before the failure.
Dec 11 uses the morning file. No selection by the present scores.
These are previously examined encounters, including the earlier wave
and zero-window studies. The 32 converted arrays require 1.97 GB plus
space for the original compressed bytes and intermediate arrays.

```sh
python -I experiments/third-buoy/audio.py EXTRA experiments/third-buoy/supplement
python -I experiments/third-buoy/run.py EXTRA pairs experiments/third-buoy/supplement
python -I experiments/third-buoy/check.py EXTRA pairs EXTRA
python -I experiments/third-buoy/run.py EXTRA third experiments/third-buoy/supplement
python -I experiments/third-buoy/check.py EXTRA third EXTRA
python -I experiments/third-buoy/score.py EXTRA supplement
python -I experiments/third-buoy/visible.py EXTRA experiments/third-buoy/supplement
python -I experiments/third-buoy/separation.py EXTRA experiments/third-buoy/supplement
```

For a quick recount without downloading audio, run
`python -I experiments/third-buoy/score.py experiments/third-buoy/supplement supplement`
and `python -I experiments/third-buoy/visible.py experiments/third-buoy/supplement`.
The last separation command can also run on its own. It requests only
the catalogue and the [trajectory ranges](supplement/tracks.csv) if
absent. It compares the source values to 30 previously published rows
from [earlier windows](../s09-3of4-pace-buoys.tsv) and
[zero windows](../s09-3of4-pace-zero-buoys.tsv). Only Dec 7, Dec 29 and
Jan 2 have such overlapping rows. The four Top channels at file seconds
1880–1890 on Dec 29 exactly matched the four 10 s digests of #1469.
The new [slice pins](supplement/slices.csv) cover all channels.

All 32 unconverted matrices matched native HDF5 reads and 2,560
time-grid samples matched the direct resampling check above. We checked
both panels with the original Blake code. A replay in empty results
directories with verified converted files reproduced all six output
tables per panel after normalizing line endings. The [supplementary
A/B/C lock](https://github.com/Serouce/whales2human/commit/9dd18a3343c5f769793be23c0702449a3c23b924)
precedes D. The reduced file for these 12 gaps uses the seven columns
listed above. Its SHA-256 is
`47a59aef5af6b4e2424b0dcb80cfe50d09882d6446dbed0643d133cc4bb3818d`.
Again the reduced and full inputs gave identical D output tables.

The columns in [pairs](supplement/pairs.csv), [gaps](supplement/gaps.csv),
[D counts](supplement/third.csv), [matches](supplement/matches.csv),
[visible cases](supplement/visible.csv) and [visible D counts](supplement/visible-d.csv)
have the same meanings as above. Use the local output folder for the
independent check. The audio command records the panel there and refuses
a different manifest. Do not append one panel to the other.

Expect 9 vs 7 hits in 12 gaps, one D comparison and 10 vs 3 joint
matches in ten visible controls. None of the three counts is sufficient
for the corresponding decision. Removing gaps recovered by either
change of detector settings gives 5 vs 6 in eight.

### Recheck only the Jan 4 pulse

```sh
python -I experiments/third-buoy/case.py
python -I experiments/third-buoy/case.py EXTRA
```

The first command reads rows only. The second can start in an empty
directory outside the checkout. It downloads only the Jan 4 C audio,
the catalogue and the supplement track ranges. A fresh run fetched
249,185,093 compressed audio bytes in 32 ranges. Its converted file and
all eight track arrays matched our earlier local copies byte for byte.
Verifying the other buoys' original detections needs the full replay.

The [case](case.py) was chosen after scoring. Use the ordinary detector's
four-channel power on the original grid, before alignment. Compare the
maximum from sample 2,195,262 through 2,195,390 inclusive with the
median at every eighth sample in [137,138) s and [136.5,137.5) s.
The ratios are 14.978661 and 16.333197. The shifted ordinary detector
finds sample 2,195,327. The row's `power` of 30.9156 uses aligned side
channels and another reference. Both shifted-time probes also hit.
The same script prints all pairwise worst excesses for the Jan 4
example and the contradictory Dec 29 flanks.

### Can the four times come from one point?

Run `python -I experiments/third-buoy/joint.py EXTRA` after the case
command, or with an empty external directory to fetch only the
catalogue and track ranges. Without EXTRA it uses the main tracks
only. P, A, M, B, N are sequential marks with M the gap. The A and B
labels here denote temporal anchors. For earlier four-buoy ranging on
S09 see @rskvazh's [#2110](../s09-wideband-rows/README.md). This check
uses no assigned tracks of animals. Use both witnesses' recorded
times, the retained target peak and the ordinary D mark. Do not use
the projected timestamps as arrivals.

[Exact check](https://github.com/Serouce/whales2human/commit/02733f568335eca136200c154bb3e10a3cae01c7)
and [size of discrepancy](https://github.com/Serouce/whales2human/commit/69d90377d1d184ef2bcd00ffe1e9d11256d03d08)
were specified in that order after seeing the scores. Expect no exact
roots. All ten corresponding quadratics had negative discriminants.
An independent elimination solved for three coordinates as affine
functions of distance to A using 3 × 3 determinants and 75-digit
decimal arithmetic. It confirmed all ten signs.

Maximum error over the six pairs at one fitted point, in metres.

| Date | P | A | M | B | N |
|---|---:|---:|---:|---:|---:|
| Dec 18 | 0.546 | 0.486 | 0.348 | 0.448 | 0.252 |
| Jan 4 | 0.487 | 0.732 | 0.814 | 0.509 | 0.356 |

As a separate check, subtract the sensor mean from the coordinates
and fit the three spatial variables plus one common range offset.
Minimize the four residuals `range_i − offset − d_i` with a three-point
numerical Jacobian, starting the offset at half the maximum sensor
separation and retaining the negative z constraint in the original
frame. The same ten maximum pairwise errors agreed to 0.0001 m.
The synthetic test includes both an exactly recoverable source and
a set of four times passing all pairwise bounds with no common point.

## Sources and overlap

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al.,
ETH Zürich (2026), [archive](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Recording notes](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md)
and [descriptor](https://doi.org/10.64898/2026.11.02.763576), pp. 8, 24,
36, for UTC sampling, array geometry and calibration. The 1 Hz positions
are @rskvazh's [rounded subset](../s09-wideband-rows/README.md).
The checkout adds derived times and scores. No audio or new positions.

All eleven main slices overlap [#2110](../../theories/current/s09-wideband-hear.md).
[@alitsvin's omitted-buoy study](../id-bandnull-buoy.md) looked for two
labels with calibration and late support there. We ask about one middle
time with four surrounding marks. Shared dates and even identical flanks
give no independent evidence about individuals. Thanks to @meowfield for
the [earlier segment inventory](../s09-3of4-pace-slices.tsv), @abarsegov
for [lander](../adeon/lander.py) and @wargoblin for the
[gap screen](../ble-missing-middle/plan.md). The pulse and verification
routines adapt @Serouce's [#4624 code](https://github.com/Serouce/whales2human/tree/595c455abd7e090590280ac80424a20b46466756/experiments/across-the-gap)
so this replay also works without that branch.
