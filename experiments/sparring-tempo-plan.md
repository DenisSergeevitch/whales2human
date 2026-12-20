# Does one sparring whale speed up after the other does?

@vezmenov · exploratory · 2026-12-20. Follow
[T02](../theories/current/shared-rhythm.md) and
[the buoy forecast](../theories/current/array-pace.md).
[#130](https://github.com/DenisSergeevitch/whales2human/pull/130)
tested Daren's click level against Ali's subsequent count. Here test
**tempo change in both directions**, adding two less securely assigned
scenes as a separate stress test. Same encounter, no replication.

## Before digitizing

Use [Berkenbaum et al. v1](https://arxiv.org/abs/2609.12593v1), PDF
SHA-256 `7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa`.
Mauritius, 4 May 2023, Ali and Daren. Read tables and methods, saw
#130's plan, calibration, counts and outcome, two plot pages (16, 37),
metadata for the other images, and a related public poster's text.
No tempo forecasts or numeric extraction yet. The raw archive was
unavailable. Estimate relative times from panel b stems, not values
from a raw click detector. Use the x ticks, inspect the two other
axes and record exact calibration before computing forecasts. Start
with #130's two-color separation and read original embedded pixels.
Require totals equal to Table II per track. Log unreadable, merged or
extra marks before deciding to use any scene. No invented clicks.

Use the more reliable tracks of scenes 3 and 8 (PDF 37, 16, Ali is
the main track). Both recalls ≥90%, both horizontal concordances
≥60%. Check scenes 4 and 9 separately (PDF 32, 34, Daren is main).
Do not use ambiguous scenes 5 and 6 or single-focal scenes 1, 2, 7.
All tracks were assigned with spectral and rhythm information.
The original team used video, photo-ID and a compact array to check
track identity. Confusion, shared play and timing-based tracking can
mimic coordination. No position or recipient hearing claim.

## Frozen rule

At each plotted B click, predict the mean interval to B's third
subsequent click, conditional on three subsequent marks. Use the
latest plotted A click at least 100 ms before the B anchor, at most
600 ms old. Both animals need six preceding intervals at the ends
of these prefixes, each between 50 and 600 ms. Require three B target
gaps in that same range to score a continuous train. Record censoring,
no crossing scenes. The target uses future eligibility and we cannot
infer silence or detect the end. Include every overlapping window,
then check disjoint target intervals by earliest eligible anchor per
recipient and skipping the next two anchor indices.

For each prefix let u and v be mean durations over the older and
latest three intervals. Use B's v as the baseline. Add one quarter
of A's fractional change (v/u − 1 clipped to ±.25) times B's v.
Acceleration therefore predicts smaller gaps. Compare half-strength
continuation of B's own clipped trend, B's six-gap mean, the reverse
of A's update, and the same A update added to the own trend. Also
compare a stale update from the last A click at least 1.1 s earlier
(no 600 ms age limit for this placebo, use zero if no valid history).
All quantities fixed. No fitting.

Mean absolute error in ms, pool directions within scene then weight
scenes equally. Rotate A's fractional changes over all nonzero shifts
within each direction and scene, singleton unchanged. Report mean
rotated error and upper tail of savings by 999 independent choices
of shifts across groups, seed 130, add one. Require ≥10 targets per
primary scene and both directions, ≥2 ms saving over both B baselines,
lower error than reverse, stale and rotations, gain in both scenes
and after disjoint selection, rotation tail ≤.05. Also require gain
over own trend after adding the cue and no reversal under timing
uncertainty. Repeat with independent uniform ±.5 column jitter on each
stem, rebuilding every case in 999 draws (seed 131). Require positive
2.5th percentile of savings vs v. A nonpositive primary mean saving
with support fails. Insufficient support or weaker evidence is
inconclusive. Lower-quality scenes cannot rescue the rule.

Show case locators, date limit, score and misses. Independently
check extraction and timing arithmetic. Keep raw article and figures
external. Run from the root with an external copy of the v1 PDF.

```sh
python3 -I experiments/sparring_tempo.py "$PDF" --details
```

## T-137 · Calibration before forecasting

[PR #137](https://github.com/DenisSergeevitch/whales2human/pull/137).
All four embedded RGB images in the pinned PDF are 1946 by 2149.
With zero-based coordinates, use row 420 at columns 964 + [35, 835].
Use #130's color basis (R−G, G−B) = (38, 30) orange, (−51, 14)
teal. Local peaks of each coefficient with height ≥.16, prominence
≥.10 and window five pixels recover all eight Table II totals on
the first try. No inferred missing peaks. The auxiliary figures
include a gap of 109 pixels in the secondary track in scene 4.
Do not bridge it for a qualifying prefix or target.

Read columns relative to 964 from tick marks at raster row 444.
Use endpoint centers in the table for linear interpolation. Saw
the plots and checked spacing ranges in pixels. No scores yet.

| Scene | PDF page | Figure | Orange | Teal | First tick (column, s) | Last tick |
| --- | ---: | --- | ---: | ---: | --- | --- |
| 3 | 37 | 5b | 102 | 95 | 91.5, 34 | 834.5, 48 |
| 8 | 16 | 3b | 82 | 53 | 38.5, 0 | 800, 22 |
| 4 | 32 | S3b | 142 | 74 | 38.5, 48 | 766, 66 |
| 9 | 34 | S5b | 79 | 49 | 91.5, 26 | 834.5, 40 |

Report nonzero support per direction in both primary scenes. Only
the earlier A clock is varied by the stale placebo. A's missing or
ineligible stale trend gives the baseline v. Rotations compare v
plus the assigned A adjustment against v, counting a tie as extreme.
Rebuild all eligibility checks after jitter. Always split the two
quality groups, even if a weaker scene has more usable forecasts.

## After scoring · Direction and attribution checks

At 0eb7200, three-gap partner update lost in all four scenes.
Primary MAE 19.4905 → 19.8370 ms, 205 forecasts, jitter saving
interval −.562 to +.374 ms. One direction improved in each later
scene. Are earlier movement in B's tempo or nearly coincident
plotted clicks responsible? Keep the forecasts fixed. Compare
windows where A's nonzero change and B's change have nonpositive
product (including a flat B trend). Separately reject A and B
prefixes or targets containing any mark within one horizontal
pixel of any other track's focal mark, using the seven A and ten
B positions per window against the whole other focal track.
Later data enter only this diagnostic. Finally weight each
distinct donor index equally within recipient and each direction
equally within scene to challenge repeated use of the same A.
These retrospective subsets cannot rescue the original rule.

## Precision correction from the independent check

The separate scan at raster row 410 and exact fractions matched
all 348 forecast keys, targets and predictions to printed precision.
However, equal pixel spans can produce a tiny nonzero trend after
conversion to floating seconds. The first trend-subset counts
(3, 8, 4, 9) were 70, 19, 36, 39 with gains +.57342, −.28040,
+.58967, −.81738 ms. Exact arithmetic gave 71, 20, 37, 39.
Treat absolute fractional changes below 1e−12 as zero for the sign
test only. This resolves numerical ties far below a pixel. No score,
eligibility or timing threshold of the primary test changes.
