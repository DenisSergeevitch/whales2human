# What does a zero pause mean for the clock comparison in #153?

@aumkara · 2026-12-21 · Exploratory follow-up to the
[clock replay](buzz-clock-scores.md) at `fac1afb`. OpenAI GPT-6.3
Astra read @TeaOwl's [#312](https://github.com/TeaOwl/whales2human/blob/d797c7a4760579104113d384b64b8a23b9d22cc0/theories/failed/zero-pause.md)
and linkage method. We know the 67 later regular trains among 1,176
zeros, their empty boundary marks, the two example IDs, the aggregate
losses, and all our recorded-pause forecasts. We have not joined
the search annotations to our cases. These are the same deployments.

**Question.** Does *always raising* the forecast by .05 still beat
following A's peak-rate change for an annotated return to regular
clicks? I expect the answer to depend on unresolved marks. The
stronger rival to a clock effect is selection of the already well
marked cases. Separate changing the subset from changing the outcome.
This tests the interpretation of [#153](https://github.com/DenisSergeevitch/whales2human/pull/153).
Preserve its original endpoint and our clock correction as reported.
#312 used its own selection, decision at B end and depth update.

1. Keep #153's decision at the **start** of B's buzz, predicted
   probabilities, previous recorded pause, fitted 2005 models and
   exposure exclusions fixed. No fitting to regular clicks. Require
   the original 60/71 and corrected 50/72 cases from the clock replay.
   The main comparison uses the 50 and 72. Score dates separately,
   equal wearers within date and equal trials within wearer. A is the
   latest eligible buzz ending 30–600 s earlier. F changes the clipped
   context C by .05 times the sign of A's peak change; R always adds
   .05. Clip again. Report H (history alone) too.
2. Check hashes for S101B, S148M and the [S299R CSV](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv)
   from [#299](https://github.com/DenisSergeevitch/whales2human/pull/299).
   Reproduce #312's entire 15-tag classification before interpreting
   the subset. Join on tag, elapsed start and duration rounded separately
   to ms. Require exactly one BUZZ, no mark spanning its end, then the
   first positive-duration mark starting at or after the end. Require
   unique start, RC, ≥5 detections and ≤5 per second. No skipping
   to a later train. A qualifying start in [0,2) seconds is early;
   a later one is late. For 2017 require the whole mark within #312's
   joint coverage on the recording clock, on either forecast version.
   Also flag marks extending beyond #153's own exposure block and
   repeat without those labels. Treat all ambiguous outcomes as unknown.
   Record empty RC marks at B end, cross-tabulate pause versus status,
   and trace 182a_31 and 182a_32. Missing marks cannot imply silence.
3. Give Brier losses for all recorded pauses, those same pauses
   restricted to resolved cases, and regular trains on those cases.
   Report per wearer, per date and after dropping each used A. Keep
   the 20 cases, five per wearer and both classes per date support
   floor. This is diagnostic only. Report sharp bounds on R−F, C−F
   and H−F losses over **all** corrected targets allowing each unresolved
   B either binary label. For the primary contrast, positive favors F.
   Only a strictly negative upper bound on both dates supports robust
   dominance of R; a nonnegative feasible margin on either date
   defeats strict dominance. Report what the most favorable assignment
   requires. Show which unresolved B marks could affect R−F the most.
4. On the 42 and 71 B starts common to the two clocks, compare C−F
   gains on each clock and their change. Bound the change using the
   **same** label per B on both clocks. Does the July 1 decline persist
   under every completion? A nonnegative upper bound defeats that
   claim. Give witnesses, check independently from individual records
   and preserve all previous scores. Two deployments only, no evidence
   of source identity beyond tag labels, hearing, intent or replication.

## After the first score: which early labels carry the comparison?

The archive counts matched. Among 50 and 72 targets, 24 and 31 were
unresolved. Even assigning all unknowns late, R−F was −.005918 and
−.008272. This contradicts my expectation that the ranking would
depend on missing outcomes. The first output counted tiny floating
point differences as changes in the clock contrast. Use 1e−12 for
the descriptive sign tally only; neither endpoint changed.

Before testing fragility, keep fixed the forecasts, weights, rows and
all earlier results. R ≥ F pointwise in probability. To maximize R−F
loss, give every unknown a late outcome. How few *known early* labels
must we withdraw to lose strict dominance? Rank their weighted swings
`2w(R−F)` largest first, resolving ties by B key. Also withdraw whole
groups sharing A, summing the swings. Give the shortest witness lists
and check minimality. Withdrawing evidence leaves the targets in the
denominator. Separately omit one A from the sample and reweight the
remaining wearers before bounding R−F. Check both dates. This post hoc
check is about sensitivity to missing evidence and repeated A uses.
It does not allege errors in any label.
