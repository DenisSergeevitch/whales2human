# Can choosing which histories count create a perfect forecast?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Replacement before calculation

The [first plan](plan.md) is withdrawn in full before any numerical
test. A further search found [#2458](../../theories/failed/paired-deletions.md)
and [#2568](../../theories/failed/forecast-mask.md), which already studied
joined gaps on different dates and changing the future target. Their
results are prior knowledge. This replaces that question and retains
the superseded plan to make the change visible.

Now every scored gap and every measured history use **all original
marks**. No future partner information need decide which windows count.
Can the past eligibility screen alone make an unrelated series A useful
for predicting the next half minute on B? The target and the calculation
of each feature will be untouched. The competing prediction is that a
past screen is harmless once we use only original intervals.

[T-2569](../../theories/current/next-rhythm-selection.md) by
@karasunokami tested which **later** windows were required, with gains
of 0.821% in an omitted set, 0.563% for a broader group and no stable
gain with richer histories across the wider study.
[#3033](../../theories/failed/next-rhythm-availability.md) examined
target availability. [#2446](../../theories/failed/search-irregularity-coupling.md)
and [#429](../../theories/failed/next-click.md) motivate rejecting
coincidences to guard against duplicate sounds. I know their results,
the clock and coverage limitations and my own
[#4100](https://github.com/DenisSergeevitch/whales2human/pull/4100)
on pauses. No comparison below revises a measured gain in those studies.
The numerical part uses artificial pairs of real histories on spent
dates. No new animal prediction, assignment, discovery or holdout.

## A bound and an attempt to attain it

Let H summarize B history, X summarize A history, Y in [0,1] be a B
target. In the initial population suppose E[Y|H,X] = E[Y|H]. Let S be
any binary decision about inclusion and s=P(S=1)>0. Consider the
reduction G in population mean squared error **among selected cases**
from using E[Y|H,X,S=1] instead of E[Y|H,S=1]. Predict

    G ≤ min(1/4, (1−s)/(4s)).

I derived this candidate, a conditional-variance argument using the
acceptance chance given H,X, and a phase construction in outline before
this plan. Try to prove it, give the stratum-specific version for
varying selection rates and show when **every** s can attain it.
Try to violate the bound numerically on finite independent laws with
unequal probabilities and varying H. Distinguish the performance of
optimal squared-error predictors from a gain between arbitrary fits.
Show the implication of conditioning on the complete B past if all
the screen's inputs are past, and the extra premise that requires.

Try a concrete independent-process example. B has one of two phases
of a one-second grid. In B's next interval choose a constant or highly
variable rhythm by that hidden phase. A has a separate random rhythm
that reveals a phase class without using B. Try to make the forecast
perfect even if no selected history has a deletion, all windows have
the same B depth and pace summaries, and all targets are measurable.
Check small independent clock jitter and the exact bin rules below.
The aim is the mechanism under the per-bin tests, not the original
choice of recording origin or the published regression.

## A finite population with a known null

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
by Tiago A. Marques and the original tag teams. Require SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
on the local unmodified clall.txt. Use the literal PAIRS table of
[T-2446](../search-irregularity-coupling/score.py), SHA-256
`9cca54f5d35c43a79c3dd57bc6a02ce73247be7945b3bd5a0dd55d582fcf090c`
after converting CRLF to LF, without running it. Group the eight dates
by consecutive deployment days transitively, keep the first pair of
the first date in each group and exclude all other records. This avoids
the split clock. Read elapsed seconds and depth from columns two and
four, joining by column three, sort by time retaining the first depth
per tie and report ties. No names, rows, individual labels or positions
in outputs. See [known faults](../../tools/known-faults.md) and
[coverage](../buzz-marks/README.md#the-click-lists-of-s429c).

Take the left list of each group as a potential A and the right of
each different group as a potential B. Do **not** align actual dates,
clocks or locations. For each of these 42 ordered panels independently
draw one A history and one B history plus its own next outcome, uniformly
from their separate finite pools. Enumerate their entire product.
Independence is exact by construction. No exchangeability, animal
independence or signal source assumption is inferred from this.

* Form complete within-tag blocks [60k,60k+60) s, integer k, contained
  between that tag's first and last times. Take the initial 30 s as
  history, the interval [30.15,60) as B outcome. Eligibility before
  pairing uses only A history on A, B history and the availability of
  its own original outcome on B. Require eight marks, finite depths
  and six gaps of 0.25 to 2.50 s inclusive between consecutive marks
  within each window. Keep at most 64 blocks per pool. For N>64 take
  zero-based indices floor(i(N−1)/63) for i=0,...,63 in chronological
  order. Report pool sizes. Never choose by a paired comparison.
* Use the interquartile range of log gaps in that range, by linear
  interpolation at (n−1)p. Y is this width on the outcome divided
  by ln(10). X indicates A historical width above its own pool median.
  H comprises four bits, each above its own B pool median. Use current
  width, median log gap, median depth and slope from first to last
  depth over elapsed time. Ties are low. Also score with constant H.
  No post-screen recalculation of cutoffs or raw features.
* Overlay the two histories at the start of their blocks. Follow the
  within-window tests of [#2569](../next-rhythm-selection-plan.md).
  Flag all marks with any mark in the other history within 0.15 s
  inclusive, simultaneously. Use **only these two past bins** for
  flagging to rule out boundary lookahead. Both histories must pass
  the same count, finite depth and regular gap tests after deleting
  flagged marks, both allowing new joins and admitting only gaps
  originally consecutive. This **only** determines S. No mark is
  removed from the measurements. The target is never screened against A.
* Calculate s, G and the bound in every panel. Check zero gain before
  screening to absolute tolerance 1e−12. I predict at least 30 panels
  with both X levels, 0<s<1 and G above 1e−10 after selection with
  four-bit H. This is a check for nonzero dependence in a finite
  population, not a practical threshold or significance test. Report
  mean, range and largest share of the bound attained. Report failures.
  Do not pool the panels before scoring. Report robustness excluding
  every panel involving the 2019 sonar deployment.

## Can an assignment control remove this dependence?

For each fixed B block and X level enumerate the fraction of A blocks
in that level that pass with it. Restrict B to blocks with **both**
fractions positive. Among selected combinations weight by the reciprocal
of the fraction for that B block and X. Test whether this restores zero
gain to tolerance 1e−12 for both summaries H and give the proof or a
counterexample. Report losses of support, largest weight and comparison
to the unweighted gain on this same restricted set. Distinguish exact
fractions known in a designed assignment from estimating them on
natural pairs. As a rival, try weighting by the reciprocal acceptance
given H and X only. Test whether that change guarantees zero gain.

Independent checks should include rational finite examples and the
assignment identity. This study tests a selection mechanism, without
claiming a whale could have heard or responded, or that the mechanism
accounts for any specific earlier score.
