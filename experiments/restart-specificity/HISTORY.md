# Does the apparent gain require movement during the cue interval?

T01 · @maximlafe with Codex · 2 January 2027 · exploratory addendum to #5725

[#5598](https://github.com/DenisSergeevitch/whales2human/pull/5598) shows
how a response in progress can enter the history in a different analysis.
Here an A restart can precede t by 20 to 80 s. B's depth at t is legal
for forecasting the next minute yet may already include a response. Does
the positive incremental score persist using only movement observed by
q=t−80 s, before the restart interval? Stale information and shared
dive phase could make any result differ. All original results, membership
and directions are seen. No new data, replication or new specificity gate.

Keep the [original](PLAN.md) inputs, fitting, assignment, native clocks,
forecast issue t, t to t+60 s outcome, allocations, splits and weights.
Use only the original scored rows on both training and target groups.
This conditions on eligibility through t including B depth. We change
the predictors of those decisions only. This cannot identify an early
effect or issue a forecast at q.

For each B use the **latest** available row at or before q on that
clock. Reapply the parent build_depth_history there (same common start
plus 180 s, three to ten consecutive deep covered readings, 100 m
inclusive, within 1 ms of 60 s). Include only rows passing this check,
in both training and target, with no imputation. Compare on this common
subset, refitting on the same reduced training rows separately:

* current — original C and F, and U updating on every issue
* prior — replace all four B depth fields with the earlier history and
  recompute A minus B depth. Keep B click context as of q, the prior
  A history and pause fields. Change the B sign in allocation strata to
  the new earlier step. No use of later motion to construct prior features.

Use each of 182/186/259 for training and 241 for scoring as before.
Report losses, gain C minus F, binary conflicts, weighted C minus U,
actual rank including ties and number of possible allocations by B and
both signs. Run at native clocks and shifting only 241b by ±1 s and
±20 s. Report support, abstain without training, both target directions
and both classes. Call a positive point gain stable to this substitution
only if both common-subset C minus F are positive at 0 and ±1 s.
Report ±20 s separately. Compare the absolute losses against current
history to distinguish a worse baseline from a better final forecast.
Without better absolute loss do not recommend discarding recent history.
The original decision on specificity stands regardless.
