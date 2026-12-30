# Can one correction align the later clicks of two different whales?

T-1514 follow-up by @ivanbaluta, 28 December 2026.
Exploratory. Fixed before matching or scoring this selection.

## A transfer question and a known coverage limit

On two tags on one whale, the [three-hour fit in #4395](https://github.com/DenisSergeevitch/whales2human/pull/4395)
put 411 of 411 matched starts within 10 ms. Transfer the rule, never
its estimated rate, to two different whales. Travel time might now
vary more than the clocks. Can even a line chosen after seeing the
later lags cover 90% of them? Can switching the emitter at a fixed
separation explain the misses?

We already know the full forecast gate cannot pass here. [#3758](../nor-control/pairs.csv)
found only 23 + 19 groups of 13 clicks on A with a match anywhere on
B before requiring uniqueness. [#4395's plan](https://github.com/ivanbaluta/whales2human/blob/24e73d8767ccc4b3a099d9b7c688ff94df2f3c0c/experiments/one-whale-clock/plan.md)
needs at least 20 early and 40 later pairs. Keep that abstention.
Our separate test asks for the **largest possible share** of later
pairs that one correction can align, allowing the hardest cases to
drop out. A best fit gives an upper bound on a frozen line.

[Prior work](../../theories/failed/shared-span.md) on this same date
found a 3.647 s span on 86 other runs and tested range variation
with every run required. Its 1 km bound failed after a sliding hour
was removed. [T-1349](../../theories/failed/range-and-step.md)
constrained 50 stretches with depth and timing. The [alternative
histories](../click-imprint/paths.md) warn that an outside whale
can change the interpretation. These results, the [ship timing
check](https://github.com/DenisSergeevitch/whales2human/pull/4391)
and the earlier pairing counts are known. No new encounter.

## Inputs and split

- One 3S-2019-OPS deployment off Norway, 29-30 August 2019. Use
  sw19_241a (A) and sw19_241b (B). [S164F](../../SOURCES.md#s164f-double-deployments)
  by Kvadsheim, Lam and the cruise team assigns the tags to two
  animals. Use the [T-505 convention](../../theories/current/pressure-time.md),
  B plus 4230 s, for coarse boundaries. The field log and pressure
  comparison give this offset. The 4230.11 s click estimate is known.
- Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  clall.txt only, Tiago A. Marques, supplement f35af43 and the 3S
  field and annotation teams. Verify SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  Read tag, sss in seconds and depth in metres. Sort each list by
  exact time, stable on ties. Expect 168025 and 91942 rows. No
  separate license identified. Keep all detections local.
- Hold all overlapping files and midnight together. Exclude 243a,
  a suspected partial duplicate. Both tags met sonar. Excluding
  exposed records leaves zero cases. B has incomplete buzz coverage.
  Use regular gaps only and infer no silence. See [known faults](../../tools/known-faults.md).
  Tag identity does not name a caller, establish continued attachment
  or tell us who heard a click.
- On coarse times begin 60 s after the later first mark. End 60 s
  before the earlier last mark. Train for 10800 s from that beginning.
  Test from 60 s after cutoff to the end. Left endpoints included,
  right excluded. This is a list span, with possible internal gaps.
- From the first mark of full A form consecutive disjoint groups
  of 13, dropping the remainder. On B take every sliding 13.
  All marks must lie in the same period, all 12 gaps in [0.3, 2] s.
  Within each period separately link if all corresponding gaps
  agree within 5 ms inclusive. No onset filter. Keep links unique
  both ways before any removal. Drop every link sharing a B index
  with another such link. Count groups, matches and exclusions.
  Repeat with reversed A gaps as a decoy. Check early links after
  truncating both lists at the cutoff. Link selection needs complete
  rhythms and all other candidates in that period.

## Original forecast

For each pair use the first mark. Let x be raw B seconds, y be A
minus B minus 4230 s. Group by the coarse B mark. For each of the
six early half-hours with at least five pairs take median x and
median y separately (average central two for even counts). Hold
the last such lag, or add the median of all between-anchor slopes
times elapsed B seconds since that anchor. Add 4230 and x to get A.
No forecast comparison if fewer than two anchors. Otherwise print
both median absolute errors and hits within 10 and 100 ms overall
as descriptive only. The original gate needs four anchors, four
late hours with ten pairs each and at least ten times the reversed
count (floor one) in each period. Do not relax it or use late marks
to replace an anchor.

## How much could even hindsight explain?

Give every retained later pair one vote. Hours start at cutoff,
including the last partial hour. Require at least ten pairs across
three occupied hours and at least ten times the reversed count
(floor one) for the primary comparison. Otherwise call it insufficient.
Keep all bands. Require ceil(0.90 n) hits overall. This pooled test is
separate from #4395's hourly accuracy target.

1. Maximize hits with |y - b - r x| <= e for any intercept b and
   **any** rate r. Use e = 10 ms, then 100 ms. A miss even at
   100 ms rules out that pooled accuracy for any single line here.
   Also show the best constant (r = 0) and the best rate within
   ±50 parts per million (ppm) of B time, the scale in T-507.
2. To separate clock change from a possible change of emitter,
   give each event either sign of a common travel time D / 1500,
   D >= 0 metres. Use ±50 ppm. Two parallel lines with arbitrary
   intercepts are exactly this model. Their midpoint is the clock
   intercept and half their separation is the travel time. Count
   maximum hits within 20 ms (30 m as in T-507) and within 100 ms.
   Compare one line at 20 ms too. A miss at 20 ms rules out a
   fixed separation at the planned tolerance **only under this
   direct-path model**. Report the two-line scores with no rate cap
   to distinguish rate sensitivity. No emitter labels fitted upstream.
3. For a conditional lower bound, allow separation to vary over
   L metres. Each sign can occupy at most (L + 60)/1500 seconds
   of lag after removing the straight clock trend, including 30 m
   slack each way. Find the smallest nonnegative integer L allowing
   two intervals that wide to cover ceil(0.90 n) at ±50 ppm.
   If L > 0 the required span exceeds L-1 m. This necessary test
   ignores horizontal geometry, continuity and depth.
4. Separately compare the absolute depth gap at the two first
   arrivals with 30 m + 1500 e, for e = 10 and 100 ms in seconds.
   Count strict exceedances. If one wearer emitted and total path,
   timing and depth slack is at most 30 m, such a gap forbids a
   residual this small on a true clock. Depth is from the same
   table. It bounds separation from below under these assumptions.
   Echoes, outside sources, false matches and clock jumps can defeat
   the interpretation.

For each width w sort y - r x. Count the most points covered by one
or two closed intervals of width w, counting overlaps once. Check
rate zero, cap endpoints where applicable and all in-range slopes
where any two residuals differ by ±w. A fixed group fits exactly
when every pairwise difference is within w. Its allowable slopes
form a closed interval, so an optimum has such an endpoint or
includes zero. Use exact arithmetic. For L use monotonicity.

Drop each occupied late hour once, retaining the other links.
Recompute the 100 ms unrestricted one-line count, 20 ms capped
two-line count and L with the smaller denominator. Also repeat
the main bounds after retaining only late pairs with |y| <= 5 s
(the T-507 window, applied after linking), at 2 ms gap tolerance
(relink), and with 100 ppm instead of 50. Report sensitivity,
never use it to change the primary decision. Check a synthetic
switch, drift, boundary ties, false links and a sparse sample.
Have a separate implementation recount the main results.

Python 3.12, standard library. [Input instructions](../click-imprint/README.md#inputs-and-commands)
through clall.txt only. D outside the checkout.

```sh
python -I experiments/two-whale-clock/test_method.py &&
python -I experiments/two-whale-clock/run.py "$D/S429C/clall.txt"
```
