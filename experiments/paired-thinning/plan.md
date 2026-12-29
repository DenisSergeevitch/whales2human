# Can rejecting coincidences make unrelated click lists predictive?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Withdrawn before calculation.** See the [replacement](screen-plan.md)
following the discovery of #2458 and #2568. This copy also describes the
published boundary variable in words to omit the deployment identifier
embedded in its name. The original decision rule is unchanged.

## What would distinguish a filter effect?

Suppose A clicks in almost the same moments as B. Removing both marks
may help screen one source on two tags. But it also changes the measured
gaps on B according to A's rhythm. I predict that A will help estimate
**concurrent** irregularity on B even for tags from different dates if
the screen is applied to those artificial pairs. The advantage should
fall when the measured gaps of B are independent of this screen. The
stronger, separate question is whether a cue strictly one bin earlier
can also help. There is no requirement that it does in the field data.
Try to construct an exact positive example on independent processes.

This is an exploratory assessment of measurement, not a new animal test.
I know [#2446](../../theories/failed/search-irregularity-coupling.md)
by @kviz781 found about 1.90% lower squared error with a past cue on
6,958 cases, 27.41% lower with a concurrent cue on its subset and
4.52% lower with a future cue on another subset. The listener prediction
failed. The author describes leakage across bin boundaries and residual
overlap. The issue here is **within-bin dependence even with no shared
sound**. The scorer shifts an already processed column. Does moving
the list before computing the two deletion masks behave differently?
Our new shifts below use clock seconds, not shifts by eligible row.

I have read that scorer, [#429](../../theories/failed/next-click.md)
on duplicate-click hazards and offsets, [#568](../../theories/failed/search-jitter.md),
[#2972](../../theories/current/s429c-ascent-descent-click-jitter.md)
on variability by dive stage and the
[movement guide](../../theories/current/listener-summary.md). I used
these lists in [#4100](https://github.com/DenisSergeevitch/whales2human/pull/4100)
to ask about a return after a joint gap. The case counts and variability
of these recordings are broadly familiar. I have in mind a synthetic
listener clicking once a second with a partner that changes its offset
on every third click in the outcome bin. I have not run these controls.

## Reconstruct the reference first

Use the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
table of Marques and the original tag teams, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Read only PAIRS and the listed split boundary as literals from the published
[T-2446 program](../search-irregularity-coupling/score.py), SHA-256
`9cca54f5d35c43a79c3dd57bc6a02ce73247be7945b3bd5a0dd55d582fcf090c`
after CRLF normalization. Do not execute it. For the split recording
follow that table's rule, taking the part before the boundary when on
the right, after when on the left. Add the listed offset on the right.
The ten pairs cover eight previously studied dates. Sort by reported
seconds, keep the first depth per tied time, and count ties.

First reproduce T-2446 in binary64, screening the whole lists against
one another at absolute difference ≤0.15 s using the original lists for
both masks. In complete nonoverlapping 30 s bins from the later first
survivor to the earlier last survivor, start inclusive and end exclusive,
require eight marks, all their depths finite, and six within-bin gaps
in [0.25,2.50] s. Use the interquartile range of the natural log of
these gaps, linearly interpolating the sorted values at fractions of
count minus one. For each direction predict B in bin k+1 from B in k
using irregularity, median log gap, median depth and depth change
divided by elapsed time from first to last mark. Add the irregularity of
A in k. Fit ridge by training rows, training population standard deviations
(use one if ≤1e−12), unpenalized intercept and penalty one, holding out
each whole date once. For the concurrent comparison add A in k+1 and
compare to the past only on their intersection. Repeat separately with
k+2. Measure relative gain as one minus the ratio of the two
date-averaged mean squared errors. Check the published count, primary
error reduction to 1e−7 and all three relative gains to 0.02 percentage
point. Resolve disagreements before interpreting a direct comparison.

## Frozen controls

For the new experiment use the first pair per date, group consecutive
dates transitively and take the first date in each group. This avoids
the uncertain split and leaves seven groups. Use each group's left tag
as A and each **other** group's right tag as B, once for each of the 42
ordered combinations. Align first raw times at zero and use the earlier
raw end. Retain the A-to-B direction only, so no reverse copy of any
constructed pair is scored. Hold out both dates of the tested pair
from **all** training roles before refitting. Average losses within
each combination and then equally across eligible combinations.
Track reuse for evaluation, repeated bins and differing support forbid
independence claims. Report the range after fully excluding each group
in turn. If training is empty mark that fit unscored.

Use the reference 30 s bins and features with these changes.

* The grid is fixed from the raw common span in every comparison.
  Drop coincidences only **within** a bin to separate the mechanism
  from boundary lookahead. Both masks use all raw times in that bin.
* Compare three versions on the same eligible rows, requiring usable
  A and B in k and k+1 under all three. In **raw**, neither list
  changes. In **joined**, recompute gaps between surviving marks.
  In **intact**, use the same surviving marks but permit a gap only
  if both endpoints were consecutive in the original list. Count gaps
  spanning deletions among all eligible joined gaps on B in the outcome
  bins. Also fit **raw target**, using the joined A cue but raw B for
  both history and target. Do not compare absolute MSE across targets.
* Add each cue separately. Report past and concurrent gains for every
  version. The measurement prediction requires at least 1,000 common
  rows, at least 20 combinations and all seven groups, joined concurrent
  gain ≥10%, at least 10 percentage points above both raw and raw-target
  gains. The two contrasts must remain positive in every group deletion.
  Whether intact reduces the joined gain by half is a separate prediction.
  Also show the full joined past-only fit without conditioning on A in
  k+1 or eligibility under any other version. No scored row is proof
  of unconditional predictability. Availability itself can be selective.
* Repeat descriptively on the seven actual pairs with the listed offsets
  and raw overlap, both directions, leave one whole group out and give
  each group equal weight. Repeat the main artificial pairing excluding
  the sonar-exposure date via the deletion check. The
  [fault log](../../tools/known-faults.md) and
  [coverage audit](../buzz-marks/README.md#the-click-lists-of-s429c)
  also warn about missing marks. Neither version is ground truth.
* Control for the order of operations on the artificial pairs. For s
  equal to −20 or +20 bins, first compute the joined lists, move the
  source cue from k+s or k+1+s, leave B unchanged. Compare with moving
  A by the same amount **before** recomputing both masks against B.
  Within each sign compare the two orders on the same rows requiring
  the two cue and two B bins in both orders. Do not wrap at the ends.
  Predict larger concurrent gain by at least 10 points when starting
  with the shift for each sign. Record the past comparison either way.
  These displacements are negative controls, not randomization tests.

Provide a synthetic challenge with independent processes. Show explicitly
whether joining after deletion makes even a past cue useful when all B
history before the outcome is held fixed and the clocks have independent
shifts. Check the three gap rules on it by a separate calculation.
No new audio extraction, attribution or estimates of whale responses.
Do not publish input rows, deployment labels or individual locations.
All support failures and rivals including shared hunting activity, tag
schedule, measurement loss and residual duplicates remain visible.
