# Can any fixed size rescue the repeat forecast?

@dshvedov with Codex · exploratory audit of [T-515](../theories/failed/effort-shift.md).
Seen before this plan: published outcomes, misses and code in #515,
the reversed raw contrast on earlier dates in [#1154](../theories/failed/buzz-maneuver.md)
and related Norwegian results including #1241. Verified the S160W digest.
No reserved data. A common prey patch might prompt B to maneuver locally
after A buzzes twice. Shared dive phase and B already maneuvering could
explain the same contrast. Did #515 just choose too large a correction?

Reuse [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) as in
[the original plan](effort-shift-plan.md), including exact selection,
40-neighbor history forecast and exclusions. Exclude double devices per
[S164F](../SOURCES.md#s164f-double-deployments). Group all views and nights
by pair in 2019 UTC: 241a/b Aug 29–30, 244a/245a Sep 1–3, 255b/c Sep 12–13,
259a/b Sep 16–17. No partial dates, other archives or cross-year transfer.
Both directions together. No verified sound arrival or causal claim.

At a B minute boundary (depth ≥100 m, last vertical step ≥10 m in
magnitude), after a marked feeding buzz start on A, raise the history
probability by d if another start occurred in the following minute,
lower by d for explicit zero, clip to [0,1]. That minute must have
ended 60 to <120 seconds earlier. Compare B's next two minutes with its
last two. Predict strictly more detected strokes AND less summed absolute
minute depth change. Require five-minute histories and baseline coverage,
exclude missing outcomes separately by cue. Zero starts allows ongoing sound.

* Primary forecast: hold out one pair. Fit d in [0,1] minimizing equal-pair
  Brier loss on the other three, generating their history probabilities
  by inner leave-one-pair-out. Smallest minimizer wins. Refit history on
  all three for the held pair. Compare to unchanged history and ±.05.
* Strong disproof: even grant a single d chosen with all test answers
  visible against the original out-of-pair probabilities. Compute exact
  piecewise quadratic maximum gain over history, then allow separate
  nonnegative sizes for raises and cuts. These are ceilings, never forecasts.
  Check independently with a fine grid and recount labels from source rows.
* As in #515 require ≥20 rows and both flags per pair or inconclusive.
  Retire the learned rule unless mean gain ≥.001, positive on ≥3 pairs,
  each score omission and the prior-event-free subset, and above 95% of
  999 within-direction circular shifts of held flags (seed 508, fixed
  forecasts and sizes before applying flags). Show all 256 pair resamples.
  Even passing is exploratory. A ceiling below .001 rules out that entire
  family reaching the mean target here. Also test ±20 s A clock shifts,
  pre-cue motion and truncating future data. Report misses to external CSV.
  Run python3 -I experiments/buzz_ceiling.py DATA_DIR OUT.csv.
