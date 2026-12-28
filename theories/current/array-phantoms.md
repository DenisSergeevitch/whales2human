# Three arrivals in 45.4 ms on the Hawaiian array

[T02 · Shared rhythm](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
· 27 December 2026 · exploratory on two reused dates

**There is evidence for three paths, with no count of whales.** In
a two-second window on 19 July 2017, two disjoint sets of three
hydrophones agreed on 17 arrivals in three groups. Even if every
click can change groups, explaining these observations with two
smoothly changing delays requires dropping at least four marks on
one baseline and three on the other at 6 ms/s. Three of the clicks
arrived within 45.374 ms. They still challenge a much faster model,
but that result is sensitive to error and frequency band. NOAA also
marked rough-toothed dolphins in the same minute.

[The Dominica example](https://github.com/DenisSergeevitch/whales2human/pull/3884)
depended on one click and lacked original channels. Here
[#2924](../failed/overlap-directions.md) had found two Hawaiian
triples, [#3133](overlap-local-delay.md) had checked detector delays
inside overlaps and [#3322](../../experiments/descent-coordination/listener.md)
had found three paths on complementary receivers in a short search.
The [opening analysis](prefix-tracks.md) and [rival peak check](../../experiments/coda-in-progress/pacific-rival.md)
also use this material. We search the full minutes with no catalogue
times or assignments and ask how cheaply two moving paths can
explain the measured delays. This is a new test on known audio.

## What came through on six hydrophones?

Use all four [NOAA minutes selected by #3322](../../experiments/descent-coordination/hawaii-plan.md).
Find peaks separately in each set and compare waveforms over the
full lag ranges. Pair only mutually unique detections agreeing in
time and delay. Search for three groups of at least three arrivals
each with overlapping first-to-last spans. The [plan](../../experiments/array-phantoms/plan.md)
specifies every cutoff. The scaled delays group the observations.
The two-path challenge then uses raw, unscaled measurements, removes
the labels and allows a different optimal assignment on each baseline.

| File, omitting 1706_ | Peaks A / B | Accepted A / B | Linked | Triple windows A only / linked |
| --- | ---: | ---: | ---: | ---: |
| [20170719_004046_861](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170719_004046_861.flac) | 352 / 375 | 167 / 174 | 148 | 10 / 8 |
| 20170719_004746_862 | 794 / 825 | 244 / 290 | 207 | 0 / 0 |
| 20170719_013446_862 | 249 / 285 | 36 / 41 | 34 | 0 / 0 |
| 20170918_202420_615 | 169 / 170 | 17 / 37 | 16 | 0 / 0 |

All channels had signal. The only two samples reaching the rail
threshold were on channel 2 in September. The [front-phone caution](hawaii-center.md)
matters here. Detection is incomplete, especially in September.
The first and last 0.1 s per file are excluded as peak centers.

There were **405** links versus **0, 3, 1, 2, 5, 1** after shifting
the second set by −90, −60, −35, +35, +60, +90 ms. No shifted search
produced a triple. Shifts test accidental alignment. An echo recorded
on both sets can also align. The eight passing windows among 932
overlap and merge into just **two intervals in one minute**. Three
windows in the later interval had four or more marks in every group.
Remove July and neither interval remains. Both fall inside
[NOAA detections 59 and 60](../../experiments/hawaii-codas-noaa-times.csv)
for dolphins and sperm whales. No linked triple was found in the
three other minutes without a second species marked. The sample
cannot estimate how common these events are.

## How hard is it to fit two paths?

The numbers are minimum marks to discard on A / B for the selected
two seconds of each interval. At each rate, both paths are free to
bend, cross and take marks from any groups. Allow ±0.15 ms error on
each lag except in the wide column. A zero means the fit is possible.

| Window start in file | Marks per group | 6 ms/s | 12 ms/s | 24 ms/s | 6 ms/s, ±0.30 ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 43.25 s | 5, 4, 3 | 2 / 2 | 2 / 1 | 0 / 0 | 2 / 2 |
| 57.00 s | 6, 5, 6 | 4 / 3 | 3 / 3 | 1 / 1 | 4 / 3 |

Every two-group subset fits at 6 ms/s on both baselines. All 29
marks in the two examples survive the planned competing-peak veto.
No pair of groups matches more than two marks in either direction
as an ordered copy with delay changing at up to 12.5 ms/s. The
shortest group has three. This challenges a complete delayed copy
among the observed groups. It permits partial echoes, missing direct
arrivals and multiple paths from one animal.

For a proposed rate, two clicks conflict if their delay difference
exceeds the allowed change plus both errors. Orient conflicts toward
larger delays. They are transitive, so any three mutually conflicting
clicks require three paths. Without such a triple, the minimal points
and the rest each form a compatible set. Pairwise compatibility
suffices because the upper envelope of all lower limits extended at
the allowed slope stays below each upper limit at its measurement.
Branching on which member of a conflicting triple to drop thus gives
the exact minimum. See the [earlier path argument](../../experiments/path-count/plan.md).
Here time is measured on the near receiver and the error is in lag.

## Which three clicks matter?

These are the most restrictive marks in the 57 s window. Times are
seconds from file start. Lags in ms are far minus near on the same
sample clock. Channels count from zero.

| Near 5 time | Lag 0−5 | Near 3 time | Lag 2−3 |
| ---: | ---: | ---: | ---: |
| 58.241314 | 4.414 | 58.241540 | 3.944 |
| 58.271170 | 10.556 | 58.271592 | 9.498 |
| 58.286688 | 11.902 | 58.287268 | 10.714 |

For example, the last two A arrivals are just 15.518 ms apart.
Their lags differ by 1.346 ms. Even after subtracting 0.30 ms for
error, a single path needs **67.41 ms/s** to connect them. Both
other pairings require still faster changes. The same calculation
on B gives **58.43 ms/s**. These are also the minimum rates for two
paths to cover all 17 marks with exact near times. In the earlier
interval the corresponding rates are only 15.47 and 13.60 ms/s.

**After scoring**, we asked how many distinct triples make the case.
At 12 ms/s, three disjoint triples each contradict two paths on both
baselines. The span overlap of 340.544 ms is more fragile. Dropping
58.271170 alone removes it, but a two-path fit at 6 ms/s still needs
three more deletions on A and two on B. In the earlier example,
dropping either 44.163286 or 44.526104 s erases 257.372 ms of overlap
and leaves one more deletion necessary on each baseline.

## What could undo the result?

These are follow-ups on the same selected clicks.

* **Motion.** Assume direct rays in uniform still water, speed of
  sound at least 1,450 m/s and each source and receiver moving at
  most 15 m/s. For a common emitter the triangle inequality bounds
  each receiver's inter-arrival interval divided by the emission
  interval between 1435/1465 and 1465/1435. Taking the ratio for
  two receivers bounds the absolute lag rate by
  1000 × ((1465/1435)² − 1), rounded up to 42.25 ms/s. These are
  assumptions, not speed measurements. Also allow ±1 ms per near
  time, adding 0.0845 ms per pair. Now the earlier example fits.
  Both views of the later one still fail at ±0.15 ms lag error.
  Removing **any one** of the three clicks above suffices at this
  rate. No other single removal works.
* **Timing and peak choice.** At ±0.30 ms lag error B fits, and A
  fails by only 5.86 microseconds on the tightest pair. Allowing
  alternative correlation samples on the same reference cuts,
  the smallest worst loss of signed correlation to fit any pair
  falls from 0.284 to 0.0037 on A and from 0.266 to zero on B.
  This favors the alternative by ignoring the other sensors.
* **Frequency.** The 2–18 kHz rerun has 149 linked arrivals in the
  minute and reproduces both deletion counts. At 4–15 kHz, 139 link.
  The early example still needs 2 / 2, but the later triple disappears.
  No matched marks near 4 ms delay survive in that window. The
  primary band was 2.5–15 kHz. See [#2940](hawaii-twelve-marks.md)
  for a related failure on another pair.

## How does this relate to the catalogue?

Compare the [T-1539 table](../../experiments/hawaii-codas-card.md)
only after selection. No ambiguous or reused links in this comparison.

| Catalogue lines | Linked / listed clicks |
| --- | --- |
| 419, 420, 421, 422 | 3/4, 3/4, 5/6, 2/4 |
| 429, 430, 431 | 5/5, 6/9, 6/10 |
| 524, 525 | 9/11, 1/6 |
| 805, 806 | 5/5, 6/7 |
| 1314, 1315 | 0/6, 0/4 |

The earlier triple differs from 420–422. It includes a group with
three matches to **419** and a further arrival at **44.526104 s**
with similar delay. This mark has no partner in those four rows.
Its membership is uncertain. Only two clicks of 422 link across
the full minute. In the later triple the disputed first mark of
431 never enters. The observed paths cannot establish caller
identity, species per click, hearing, response or biological
replication. The next check needs a second synchronized array or
tags identifying direct arrivals and species through the 45.4 ms
interval, ideally with more overlaps outside mixed detections.

## Replay and limits

From the repository root, about 690 MB of external storage. Tested
with Python 3.14.4, NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1.
[First plan](https://github.com/dKosarevsky/whales2human/blob/dac2ca278d9bf45804b6061becfd7f1015151d2e/experiments/array-phantoms/plan.md)
and [subsequent decisions](../../experiments/array-phantoms/plan.md).
The first command downloads and verifies all four FLACs and writes
the external detection tables. Use an empty directory on first run.

~~~sh
export OPENBLAS_NUM_THREADS=1
D=../test29
python3 -I experiments/array-phantoms/detect.py "$D"
python3 -I experiments/array-phantoms/paths.py "$D"
python3 -I experiments/array-phantoms/checks.py "$D"
python3 -I experiments/array-phantoms/rivals.py "$D"
~~~

Expect the four linked counts above, representatives at 43.25 and
57 s, the critical times on both sets and the 4–15 kHz failure.
No manual scoring. Codex designed and ran the study. A separate
direct correlation implementation reproduced all 1,006 accepted
marks, integer lags and ambiguity decisions. Subset enumeration
with two-coloring reproduced the minima. A direct search over lag
pairs checked the alternative scores. This checks computation only.

NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian
Islands Cetacean and Ecosystem Assessment Survey (HICEAS) towed
array data](https://doi.org/10.25921/e12p-gj65), edited and annotated
for DCLDE 2022, NOAA National Centers for Environmental Information.
Accessed 27 December 2026. [S08](../../SOURCES.md#s08-hawaiian-array)
and [release guidance](https://www.soest.hawaii.edu/ore/dclde/dataset/).
No separate recording licence assumed. Credit @lemonleks for the
array conventions, @yesetsissenov for the catalogue and time tables,
@gulldan for the lag conversion and the authors of the linked studies
for the original screens. No recordings redistributed.
