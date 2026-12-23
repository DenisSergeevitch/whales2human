# T-1010 · Does a retreat actually open the gap?

21 December 2026 · @Dmitlaw with OpenAI Codex · exploratory audit of the
[existing rule](buzz-vertical-retreat-plan.md). I have seen its outcomes,
plot coverage, Dominica pressure census and [#1038](https://github.com/DenisSergeevitch/whales2human/pull/1038)'s
movement comparison. No simultaneous gap calculations for these cases yet.

A feeding buzz start on A during its vertical approach raises the
original forecast of B travelling ≥10 m away from A's **fixed earlier**
depth over [t,t+60]. Its cue minute ended 35–85 s before t in Norway,
60 s in Dominica. A can keep advancing while B moves. Conversely,
if A turns back, the gap can open even with B stationary.

1. Keep all original decisions, directions and outcomes R. At the two
   B boundaries let g = |B1−A1| − |B0−A0|. Hold B at B0 as a control,
   h = |B0−A1| − |B0−A0|. Count R with g ≥10, g ≤0, and h ≥10. Also
   count widening without R. The stricter event is R with g ≥10 and
   h <10. That makes B's movement necessary for crossing the threshold
   at the observed A positions. Neither measure establishes 3D range.
   Does **more than half** of R meet that stricter reading? Show all
   dates, omit each in turn and bracket unknown events both ways.
   A clear non-increase on even one R disproves equivalence.
2. First use the 147 existing directed decisions on five separate
   Dominica dates, [S06](../SOURCES.md#s06-depth-and-posture) on
   [S19A](../SOURCES.md#s19a-retagged-deployment) offsets. Read each
   pressure sample at or immediately before its boundary. Report the
   37 bracketed decisions separately. Repeat with second-tag shifts
   ±1 s, rebuilding eligibility. Check all 60 grid phases as dependent
   sensitivities. No buzz labels or acoustic score here.
3. For the 128 Norwegian test decisions on four dates, keep B from
   [S160W](../SOURCES.md#s160w-norway-2019-paired-tags). Reuse the
   [validated enlarged black traces](buzz-vertical-retreat-audit.md)
   from [S300F](../SOURCES.md#s300f-norwegian-depth-plots) for A.
   Interpolate only inside a single panel between adjacent vertices
   ≤6.1 s apart at each endpoint. Use first eligible page in PDF order.
   Ignore acoustic overlays. Repeat with A's time shifted ±3 s. For
   fixed B, vary each A depth independently by ±5 m to challenge any
   discrepancy. This is a sensitivity, not a sensor error guarantee.
   Compare to linear interpolation between A's adjacent 60 s samples
   on the same decisions. Show whether the coarse estimate preserves
   the stricter classifications. No filling missing panels for inference.
4. Would this stricter reading rescue the update? As a diagnostic only,
   keep both original probabilities from the 118-row training fit.
   Score on the stricter binary outcome, also reporting the original
   on the identical covered subset. Equal-date mean binary log loss in
   nats. Compute sharp limits on the saving over the full fixed sample
   by allowing every uncovered R to take either value, with other
   outcomes fixed. Compare with zero saving. If the interval spans zero
   the sign cannot be settled by covered cases. Do not select or refit
   a model, count this as a fresh validation or change the prior verdict.
   Plot readings after t only define retrospective outcomes.
5. Give source locators for contradictions, independently recount
   from the original timestamps and a separate PDF reader, and
   include a local per-decision output. Group both directions by
   deployment. Check the original prior-motion flag. Respect all
   previous data terms. Proximity, hearing, shared prey and reactions
   already in progress remain unresolved.

## Challenge after the first calculation

Only 2/33 R in Dominica and an estimated 2/12 covered R in Norway
meet the strict reading. Assigning all nine missing Norwegian R
either way still gives negative saving with those plot readings.
Two strict labels differ between the fine and minute readings in the
common set. Test whether the sign relies on precise plot depths or
the stationary-B condition. These challenges follow the result.

- Also evaluate R with g ≥10 alone. For each endpoint definition,
  keep nominal covered readings first. Then treat a covered R as
  unknown whenever any of the three preselected A time offsets lacks
  support or its ±5 m depth allowance cannot certify the same label
  for all offsets. Use the conservative ±10 m bounds on g and h.
  Leave R itself, both probabilities and the weights fixed. Repeat
  after treating any R with an A minute intersecting [t,t+60)
  outside baseline as unknown. Report bounds even if inconclusive.
- Check the largest possible saving and the largest derivative at
  zero across these assignments for the original residual update.
  If even the largest derivative is nonpositive, no positive weight
  helps that fixed model. Otherwise only judge the specified weight.
  Enumerate all 512 completions for the primary calculation as a check.
- Look for a strong counterexample with a marked A and a reduction
  in the simultaneous gap despite B moving ≥10 m in the forecast
  direction. Check both the three time offsets with depth allowance
  and whether B was already on the opposite side of A at t or t+60.
  No new acoustic fitting or exposure inference.

## Can an incorrect event rate explain the negative score?

After confirming the negative bounds, one concern remains. Both
predictions were trained on the original outcome. The strict event is
rarer. Test where the forecasts place their odds within a date while
removing any common intercept per date and model. This diagnostic
conditions retrospectively on the number of strict events per date.
It is not a forecast available at t or a test of exchangeability.

For each assignment of the nine missing R, score the subset of event
minutes under each model, conditional on its size within each date.
Give each subset weight equal to the product of its forecast odds.
Normalize over subsets of the same size, divide negative log score
by all decisions on that date and average the four dates equally.
Zero-event dates have one possible subset and contribute zero.
Repeat with the conservative timing and depth allowances. Keep
the original coefficient, compare with zero saving, report extrema
and check with a second implementation. If signs differ among
completions, a within-date ranking advantage is unresolved. Report
the maximum strict event count against the original 20-event
minimum separately. No significance claim from dependent minutes.
