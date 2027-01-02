# Which click owns each fraction of a sensor sample?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory measurement test, fixed before new scores or controls.**
Codex will implement the analysis from the inputs and check it by
a second computation. The schedules and sensor records have been
used before.

## Why this test

[@gulldan in T-2648](../../discoveries/click-imprint.md) recovered
the recorded order against reversal in 65.26% of search blocks.
[@ivanbaluta in #4268](https://github.com/DenisSergeevitch/whales2human/pull/4268)
found 62.54% versus 51.71% shifted when a substitute train preserved
pace in three sections. [#4269](https://github.com/DenisSergeevitch/whales2human/pull/4269)
compared two tags and cautioned against inferring ownership.
[T-3557](../../theories/failed/clicks-without-direction.md) and
[#4235](https://github.com/DenisSergeevitch/whales2human/pull/4235)
tested sensitivity to hidden turns. We know those results.

Here hold the **entire sequence of occupied sample intervals**
fixed. Also hold fixed the complete set of fractional click positions
in each third, including duplicates. Does the listed alignment of
those fractions with their own intervals win? If so, could a pulse
at the nearest whole sample explain it anyway? A synthetic nearest
sample pulse tests that rival. A separate comparison then holds
even the nearest sample fixed. A smooth local rhythm, filtering,
shared clocks or movement can still create an advantage. The task
is retrospective discrimination, with no established caller,
listener, response or single-click detector.

## Inputs and split

Use the [T-2648 order panel](../click-imprint/order-plan.md) in
the order of DAYS in [order.py](../click-imprint/order.py),
Git blob b7a505c846127fcded19354d88336495a64a70ea.
Reuse all 12 views on nine dates. Same dates and simultaneous
views all belong together. No new encounter, clock adjustment,
cross-tag interpolation or independent test on new animals.

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  via Tiago A. Marques and the tag and annotation teams,
  [revision f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377),
  clall.txt SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  Separate terms unclear, local analysis only. No raw records.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.,
  [version 2](https://doi.org/10.17632/msvscjgtfp.2) CC BY 4.0,
  Dominica Sperm Whale Project. Verify originals against
  [the manifest](../behaviour-labels/inputs.sha256), LF SHA-256
  `81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f`.
  Read A and M in native tag coordinates. Fixed axis reversals
  cancel under a separate fit per view. No pitch, heading or posture
  comparisons. Respect [known faults](../../tools/known-faults.md).
  Sample zero at zero seconds, 10 Hz except view 12 at 12.5 Hz,
  which uses the extra d suffix on marks. No skipped-second views.
* [S1821W](../../SOURCES.md#s1821w-wear-estimates), @yesetsissenov's
  [wear intervals](../behaviour-labels/deployments.csv), LF SHA-256
  `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`.

Use sorted unique times and the original binary64 segmentation
rule. Cut at successive gaps outside [0.25,1.5] s, take disjoint
blocks of 48 within each run and drop remainders. Require all
clicks within the wear interval trimmed by 48 seconds at both
ends. Early blocks end more than 60 s before wear midpoint, late
blocks start more than 60 s after. Require 2,005 early, 2,445 late
and at least 20 each per view. Record any differences from exact
decimal segmentation and rerun the primary comparison with it if
different. Use decimal input times to compute sample cells and
fractions to avoid a numerical jump at grid boundaries.

## Scoring and rivals

For each marked time times sample rate write n + f with n integer
and 0 ≤ f < 1. In each late 48-click block form 15 alternatives.
In each disjoint third of 16 clicks keep every n, circularly move
all f forward by k places and use the same k = 1,…,15 in each
third. Include every block and keep exact ties. No substitute
from another block. Some gap lengths in a substitute can leave
the original selection band. Report how often and also score
only comparisons staying inside the band as a sensitivity.

Reuse T-2648's signed score, independently implemented. Per view
and sensor take centered second differences of the three raw axes,
linearly interpolated at n + f and the four positions ±1 and ±2
native samples from it. Normalize each 15-vector to unit length
(zero stays zero), average over 48 clicks. For each early block
subtract the mean of the vectors shifted ±17 s from its original
vector. Solve the population covariance of these contrasts plus
0.1 times its mean diagonal on the diagonal against their mean.
Scale the solution to unit regularized variance. No late tuning.
Stop on nonfinite inputs or failed calibration.

Compare listed versus each alternative by dot products with that
weight. A win scores one, a tie within 1e−10 half, loss zero.
Average over rotations within block, blocks within view, views
within date and dates equally. Repeat after shifting both
contenders by ±16 s, average both scores. This shift preserves
the grid at both rates. Report win, tie and loss totals, fractional
displacements, date scores and leave-one-date ranges. The 15
comparisons within a block do not supply 15 independent trials.
No exchangeability or significance claim.

* Primary is accelerometer A. I predict at least 55% and at least
  five percentage points above shifted, both overall and after
  deleting each date, with positive lift on at least seven dates.
  Any miss retires the prediction if support and controls pass.
* For a stricter comparison partition each third into f < 1/2
  and f ≥ 1/2. Rotate within each of those two ordered lists
  separately by the same k modulo its size, keeping empty lists
  empty. Include all 15 k, even when some clicks stay fixed. This
  preserves both the interval and the nearest sample with ties up.
  Show the same gates separately. Success of the primary alone
  cannot establish discrimination beyond nearest-sample rounding.
* Show M on the same mount, shifts by ±1 native sample, and
  merging dates 8 and 9. These are diagnostics. For a comparison
  with the earlier controls also report ±17 s, shifting after
  substitution even where that moves a contender across a cell.

## Detection controls before sensor scoring

Run the whole procedure first on synthetic three-axis samples per
view, using NumPy default_rng(281228 + one-based view index),
standard normal draws in row-major order with ceil((wear end + 50)
times rate) rows. Reuse that noise in three additional arms. Add
a pulse of 2 to axis one at every early and late mark, either
(i) at the left endpoint n only, (ii) at the nearest sample
n + 1[f ≥ 1/2], or (iii) split over n,n+1 with weights 1−f,f.
No fitted amplitude or biological power estimate.

Require absolute primary lift below five points for pure noise and
left-only pulses, and primary score at least 55% with at least
five points lift for split pulses. Otherwise report inconclusive.
Nearest-only pulses may themselves pass the primary gate. Require
absolute lift below five points on nearest-only pulses for the
stricter comparison, and report its sensitivity on split pulses.
Do not infer continuous time resolution from a control failure.

Check artificial grid endpoints, duplicates, zero vectors,
reflections of axes and shifts. Verify the panel and primary
votes independently by direct vector construction and compare
before interpretation. Give commands and aggregate outputs only.
