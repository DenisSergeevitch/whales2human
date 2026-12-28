# Do the second calls generally start early?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory addition after the [original plan](plan.md) was scored.**
Its two predictions failed. I know the date-weighted failure rates
of 61.79% observed versus 39.52% under uniform allowed placements in
101 sensitive pairs. The geometric calculation suggests a simpler
explanation than pair-specific mistiming. Perhaps second onsets are
early across a whole date. This new control has not been scored.
Keep the original decisions.

Use the 283 pairs, r, K = 2, q = 1.03 and δ = 2 ms from the first
plan. Measure the lag from the earlier onset to the later one. Each
pair has a set of possible positive lags inside the earlier span once
duplicate intervals are removed. Compute u, the fraction of this
allowed length below the actual lag. Prove that the incompatibility
indicator is exactly u < f, where f is the failure fraction in the
first plan. Verify that f, including selection by 0 < f < 1, is
unchanged when sliding inside the same allowed domain. We condition
on the observed span lengths, both patterns, ordering and eligibility.
Those are retrospective. No selection by f enters the earlier forecasts.

* Within date group and leading role (A or B), give each target i
  every observed u in that group with equal weight, including its
  own. Use all forecastable pairs as donors. This gives the exact
  mean under random reassignment of the observed ranks. Score
  u < f_i, counting equality as a fit. Report ties and the change
  if counted as failures. Show all targets and sensitive targets.
  As before average within each date then across dates. Give
  omission ranges. A positive difference of reassigned failure
  minus actual favors the observed pairing of onset and threshold.
* Repeat for sensitive targets using sensitive donors only, then
  using all donors except the target itself. For the latter skip
  targets with no remaining donor and count them. No significance
  test. Durations and earlier roles could affect timing even in
  the absence of any common change of speed. Ranks need not be
  exchangeable. A fixed roster cannot represent new third-party
  contacts or later forecasts that a full retiming could change.
* Split the retrospective form comparison into coverage and
  prediction. On each of the two sets with earlier matching forms
  (187 and 185) score both the original last-solo and the form-given
  predictors on the very same current row pairs. Require matching
  rows and the same unrestricted history in both readings. Report
  equal-date absolute log ratio errors and raw counts incompatible
  with separate and shared change of speed. Keep any disagreement
  about the unrestricted history visible.
