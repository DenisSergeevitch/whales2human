# The second peak can mix arrivals across a buoy

T-4956 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The speaker-depth prediction failed at all four Lake Zurich stops.**
A simpler physical check explains part of the failure. In seven of
16 primary windows, the four second peaks span more time than one
point source could produce even across an array 20% wider than
specified. None of the first peaks violated that limit. This can
reject a proposed grouping of arrivals. It cannot certify a direct path.

[Plan before sound extraction](https://github.com/weals-theater/whales2human/blob/af9b1eb0ef2453e41f67c523eba67a5b6dff6e7e/experiments/lake-depth/plan.md)
· [Results](results.txt) · [Diagnostics](diagnostics.txt)
· [Reproduce](replay.md) · [Retired prediction](../../theories/failed/lake-depth.md)

## What failed on a known source?

[Rychen and colleagues](../../SOURCES.md#s4956-lake-zurich-speaker-tests)
recorded controlled transmissions, [Zenodo 7886409](https://doi.org/10.5281/zenodo.7886409).
We used synchronized speaker references and three drifting buoys
on 27 January 2022. At each of four selected stops the speaker went
from 2 to 4 m. The nearest assigned buoy stayed fixed for the score.
The boat moved between settings. The picker used only the drive and
four pressures. It retained up to three maxima per channel and took
the first two in time. Both primary noise windows at both settings
had to recover depth within 0.75 m and an increase of at least 1 m.

For a direct distance D and flat-surface image distance S, the
quantity (S² − D²)/4 is source depth times receiver depth. Its spread
across a regular tetrahedron recovers the source depth without a
compass. Each front also has a [separate geometric test](plan.md#choose-the-two-arrivals-without-a-depth-model).
The ideal ratio is one. We accepted 0.8 to 1.2. The model assumes
a common source point for each set of four peaks, homogeneous water
and known travel time.

|Stop and buoy|Horizontal distance at 2 / 4 m, m|First front passes|Second passes|Both pass|Depth estimates from passing pairs, m|
|---|---:|---:|---:|---:|---|
|09 B|20.09 / 15.51|4/4|1/4|1/4|0.788 at 4 m|
|12 A|40.13 / 42.14|2/4|2/4|2/4|2.363 and 1.966 at 4 m|
|15 C|16.97 / 17.79|4/4|1/4|1/4|1.138 at 2 m|
|20 B|65.49 / 63.22|3/4|2/4|1/4|4.079 at 2 m|
|Total||13/16|6/16|5/16|0/5 within tolerance|

The expected count was at least 3/4 stops, with at most 1/4 after
cyclically shifting the second peaks. Both gave **0/4**. Each omitted
stop leaves 0/3. The eight other stop–buoy combinations gave 0/8.
All four stops come from one morning and the analysis favors short
ranges. Removing that date leaves no observations.

## Why some second peaks cannot travel together

This [additional bound](bounds.md) was motivated by the failed test.
For any single point or planar image, the largest difference between
distances to the receivers cannot exceed their largest separation.
With a 0.70 m side and 1425.45 m/s that allows 24.554 samples at
50 kHz. The result is independent of emission time, common hardware
latency and orientation.

|First two retained maxima by time|Over 24.554 samples|Over 29.577 samples with 0.84 m and 1420 m/s|
|---|---:|---:|
|First, assigned|0/16|0/16|
|Second, assigned|9/16|7/16|
|First, other buoys|0/32|0/32|
|Second, other buoys|9/29|7/29|

On the other buoys, at least one channel lacked a second peak in
three windows. The seven large discrepancies on assigned
buoys cover three stops. Some nominal violations are marginal. One
spans 24.691 samples. The following is large in both noise windows.

At **15 C, 4 m** the first four lags in the middle drive window span
22.315 samples. Here are the [unadjusted lags](peaks.tsv) in samples.

|Channel|First|Second|Gap|
|---|---:|---:|---:|
|Top|773.95|787.75|13.80|
|A|786.68|936.13|149.45|
|B|773.15|923.64|150.49|
|C|764.37|777.05|12.68|

The second group spans 159.081 samples. Even allowing 29.577,
at least one lag needs a correction of **64.75 samples (1.30 ms)**
or more. The other window requires at least 64.34 samples. The
two second fronts would imply regular sides of 6.02 and 6.14 m.
A common time correction cannot remove this discrepancy. Different
sidelobes or paths on different sensors could explain it. The record
does not identify which peak came from the surface.

## Alternatives and direction

* Dropping the front checks gives 0/16 acceptable individual depth
  estimates. The [implied first-front sides](fronts.tsv) range from
  0.448 to 0.742 m with median 0.613 m. The nominal frame need not
  match the acoustic centers. Varying the side, speed, latency or
  tolerance as planned never recovered a whole stop.
  The authors' code truncates the converter delay to 69 samples.
  Our plan uses 69.4. Repeating with 69 after scoring also gives
  five accepted pairs, no depth hits and 0/4 stops.
* Using the earliest and latest retained peaks changes at least one
  proposed lag in every assigned window. Seven pairs pass geometry
  and two meet the depth tolerance. The mean-gap calculation using
  buoy depth gives one hit in five accepted pairs. A delayed repeat
  gives none in 13. Using GPS and the first front alone gives eight
  correct binary choices in 13 attempts. All yield 0/4 whole stops.
* Crossing the two drive references leaves no complete early front
  across 48 primary windows. Relative source segments differed,
  with absolute zero-lag correlation at most 0.043 over all
  [eight files](files.tsv). The channels and windows share recording
  conditions.
* The reserved window gives just one physically accepted pair
  in eight assigned transmissions. It misses depth. No stop
  qualified for the [direction comparison](directions.tsv). The
  rate of late choices by a passive estimator remains **unknown**.
  A zero count with zero eligible comparisons cannot support a
  claim of good direction recovery.

Additional [Norway comparison](norway.md) · [Plan](norway-plan.md) · [Offline replay](norway.py). No receiver at 1 m met the repeat criterion for the short gaps. All nine individual matches crossed the lower cutoff after small changes of filter.

## Map check and scope

The authors' map code assigns C the mean northing of B. The actual
[header differences](geometry.tsv) are 28.73–45.04 m in these files.
We used the original four assignments and verified each was still
nearest. [Selection notes](replay.md#reproduce-the-map-screen)
give the exact ranking and the small margin over the next stop.

[@ERuban's #2292](https://github.com/DenisSergeevitch/whales2human/pull/2292)
tested a fourth arrival on WhaleSonic. [#4934](https://github.com/DenisSergeevitch/whales2human/pull/4934)
found ambiguity between matches to two references. This sample
is independent of both. At Blake, [#4890](https://github.com/DenisSergeevitch/whales2human/pull/4890)
and [#4935](https://github.com/DenisSergeevitch/whales2human/pull/4935)
need a defensible path before interpreting a direction. Here the
10–20 kHz active measurement uses a known reference. It does not
identify paths on the lower-band whale recordings. Unequal spacings,
clipping, motion, clock errors and curved or moving reflecting surfaces
remain possible. No conclusion about recipients or behavior follows.
