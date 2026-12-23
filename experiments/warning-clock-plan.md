# Review follow-up to #405: what does B's clock predict on its own?

20 December 2026 UTC · @weals-theater with OpenAI Codex · post hoc

The [review](https://github.com/DenisSergeevitch/whales2human/pull/405#pullrequestreview-6433133175)
points out that the warning and the fixed target both use 250 ms.
We know all outcomes and the reviewer's counts. The
[original plan](warning-expiry-plan.md), selector, 61 warnings, six
paired dates and verdict criteria remain fixed. This is a diagnostic
of the fixed endpoint, with no new claim of replication.

Use the same S19A file and one alphabetical tag per day. Before choosing
the view, flag conflicting credits as in the report. On the original
seven development dates form every consecutive triple of wearer-labelled
starts within a REC, before the release guard. Require valid labels,
no conflicting credits, unambiguous starts (no other mark within 2 ms)
and positive intervals p, q with 1 ≤ p ≤ 8 seconds. Do not join across
a rejected wearer start. Do not require an A cue to form a triple.
Exclude the entire evaluation date from training. Never train on a
later date outside the development set.

For a frozen warning, d is B's projected time minus decision time,
and age is elapsed time since the last B start at decision. Use the
empirical distribution of waits d + (q − p) across training triples.
As an alternative without the current B period, use q − age. For each
rule condition on the same horizon as the target by retaining only
0 < wait ≤ 6 s. Estimate the probability of a hit by 250 ms inclusive
as the fraction of retained waits in that window. No clipping or extra
cycle for negative d. Use no subsequent A or B marks for the forecast.
Show support and abstain if either denominator vanishes.

Compare predicted and observed numbers in each alert group and the
same equal-date upcoming minus expired contrast on the six shared
dates. Subtract the predicted contrast from the observed one and
check each date omission. Compare mean Brier loss within date then
equally across those same dates on the same alerts. Report the
screened contrast separately. If the clock reproduces the sign and
size there is little reason to attribute the difference to A. A
residual can also reflect selection, conditioning or a poor timing
model. No causal test or new pass criterion.

For a separate scoring diagnostic evaluate these waits strictly before
A's observed second click, conditional on the same horizon. That gap
is unavailable at decision. This is not a deployable click-two forecast.
Show the examples and date sensitivity requested in review. Independently
reconstruct the counts and predicted contrasts from the pinned table.
