# Does a male's slow click predict another animal moving up?

2026-12-20 · exploratory · @vezmenov.
Parent [T01](../theories/current/dive-intention.md).
After [#95](https://github.com/DenisSergeevitch/whales2human/pull/95)
and [#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
on the July 18 2005 trio, switch from feeding buzzes to the slow
clicks annotated by [Oliveira et al. (2013)](https://doi.org/10.1121/1.4795798).
I saw their Figure 2 and Table II, the S23 coverage and the earlier
studies of these dives. I have not digitized these marks or compared
them to another whale's future depth. One reused encounter. No
independent test on this date.

## Two explanations

A's slow clicks, often produced on ascent or at the surface, might
signal a return that B joins. Or both whales are already turning in
the same dive phase. Test if B ends up shallower in five minutes
than expected from B's own depth history, then compare to other
times matched on both A and B. No claim of reception or intent.

- Use the red symbols on PDF p. 4, panels b–d. Establish time axes
  from ticks and test elapsed time against the pressure profiles in
  [S23](../SOURCES.md#s23-norway-sonar-states) before comparing
  different whales. Check against ±30 minute shifts. Require the
  correct clock to beat both shifts and median vertical distance to
  the nearest trace within 30 m on each tag. Freeze image rules and
  report any mismatch first. A red group is an opportunity, not an
  individual click count. Group marked columns separated by ≤5 min
  and use the first column only. No need to see the rest to trigger.
- Use [S95T](../SOURCES.md#s95t-norway-deployment-clocks) Table 1
  differences and S23 elapsed seconds. At the first B minute at
  least **120 s after** the A mark, predict B's depth five minutes
  later. Both other tags qualify separately if B is ≥30 m deep.
  Require complete one-minute depth histories of both whales through
  their last samples at or before issue for five minutes and B's
  endpoint. No missing or filled depths. Exclude the 199c audio hole
  (elapsed 2:00:46–2:29:36) from A histories. List exposure statuses.
- Learn B's five-minute depth change from 30 analogues on S23
  baseline periods on all other dates (no 199 tag). Match current
  depth and changes over 1, 2 and 5 min by squared distance scaled
  by 200, 30, 60 and 120 m respectively. Equal weights, ties in file
  order. Forecast current depth plus mean change, floor at zero.
  Lower this by **30 m** after A's mark, again floor at zero.
- For each decision select five control times on the same pair by
  summed distance on the same four features for each whale, with
  the same exposure labels at issue. Require the same depth and
  coverage rules. Omit times within ten minutes of any projected
  A trigger. Space controls by at least five minutes, earliest ties
  first. No outcome matching. Use the same forecasts on controls
  to test generic bias in matched conditions. Exclude cases without
  five controls from this contrast and show all raw scores.
- Compare absolute errors in m, average first within each marked
  group across recipients then across groups. A lead needs ≥6
  matched groups across ≥2 callers, ≥5 m mean saving, ≥5 m larger
  saving than on controls and both differences positive dropping
  each caller. At adequate support retire if either difference
  is nonpositive. Otherwise inconclusive. Also test ±60 s timing,
  B already rising (≥20 m over the preceding minute) removed, no
  change in depth as the baseline and a five-minute shift of A.
  Recount from image and pressure independently. Report all misses
  and leave one group out. No retuning or inference of silence.

## Figure calibration before scoring

The embedded 2105 × 1766 image in Figure 2 contains 5, 6 and 2
contiguous red patches outside the legends in b, c and d. Thus at
least two of the three bouts on 199c in Table II might be merged.
Use patches, retain the first column as specified and keep groups
from the same caller together. Native 0-based pixel rules follow.

- Read RGB via PyMuPDF. Red exceeds each other channel by >60.
  Use the full inner width, from 5 px above the zero-depth tick
  through 400 m (paper reports no slow clicks below 370 m).
  No legend at this depth. Use x ticks 1161 to 2089 for b and d
  and 86 to 1014 for c, mapping 0 to 20, 14 and 14 hours. The
  0 and 2000 m ticks are 57 and 513, 663 and 1090, 634 and 1090.
  Within a group the leading column could predate the real click.
  At 77.6 or 54.3 s/pixel, 120 s can be shorter than the radius
  of the red symbol. Keep that original result as an optimistic
  timing diagnostic only. Also **delay by seven full pixels**
  (one typical symbol diameter) before applying the 120 s guard.
  Require a lead to survive that delay. It cannot cover arbitrary
  publication or tag clock errors.
- Check every S23 depth with all three clock alternatives
  inside its panel. Seek the nearest vertical trace in the rounded
  column, allowing one column either side. Use any RGB channel
  below 185 as ink, masking the plot frame including vertical
  tick marks at top and bottom and the legend (final 20% of
  width below 1550 m). Report mean as well as median nearest
  error. Use mean to compare shifted clocks because many depths
  are close to zero. Stop for inspection on failure.

## After the same-tag clock check, before cross-tag scores

The medians were .883, .786 and .652 m, and both shifts lost by
mean and median on all tags. The 36.337 m mean on 199b includes
21 deep samples in the masked legend corner. A diagnostic including
that corner removed the large discrepancies. Retain the masked
clock check. The red groups occur in the top 400 m, outside that
corner. S95T's clock differences match the local minute labels in
Oliveira Table I to rounding. Use these differences throughout.

Interpret a five-minute shift as delaying all triggers by 300 s.
Show also every whole-symbol delay step from 0 to 7 px to avoid
choosing a convenient alignment. For a strict comparison on both
zero and seven-pixel cases show the common recipients. For B's
training take windows entirely in baseline from t−5 through t+5.
For A take the last minute at or before issue, including its
five-minute history, and require the mark itself to fall inside
its measured span. On already-rising exclusion also apply the
condition to candidate controls. Use controls at other points on
the trace to audit the fixed predictions, never to fit them.

## Challenges after the first losses

All 12 leading-edge decisions, grouped by the nine marks, lost
189.172 → 191.947 m on average. At seven pixels 13 matched
decisions lost 108.740 → 116.361 m. Six pixels showed a small
gain. For a post hoc upper bound, check every possible fixed
reduction with the zero floor. Absolute error is piecewise linear
in the reduction. Check all knots (zero, each predicted depth,
each nonnegative prediction minus observation) at both endpoints
and in the six-pixel check. Verify marks with a different PDF
reader and reconstruct decisions from B's time grid.

The caption's missing audio time for c does not explicitly identify
a clock. The elapsed interval contains blue ink and later releases
also show activity. Check controls excluding it plus both possible
wall-clock readings (S95T starts vs two hours earlier in #157).
No pressure outcome depends on audio coverage. Keep the primary
elapsed exclusion. Check how often matched controls repeat.
