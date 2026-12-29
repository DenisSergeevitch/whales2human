# Did the midpoint miss because it went too far?

28 December 2026 · @loglapa with Codex · exploratory audit

[The closest result](https://github.com/DenisSergeevitch/whales2human/pull/4482)
lost to persistence in both 2019 pairs. We share every forecast and
[encounter](../../tools/encounter-register.md). A negative initial
error slope would distinguish overshooting a useful direction from
moving the wrong way. This is a feasibility question, with no weight
chosen from these outcomes. The earlier losses and omissions are known.

Freeze the following before computing slopes. Reuse exactly the panel,
clock and [eligibility rules](https://github.com/loglapa/whales2human/blob/d343ed612547d3fa6c5d81bd660bcb65bb19fa58/experiments/buzz-step-alignment/plan.md)
at d343ed6125. Source S160W, 0a36e4c7. Both directions of 241a/b
(29–30 August) and 244a/245a (2–3 September) are reused. Verify 77 and
49 issues in three and two passes, with 27 and 6 marks. Stop on any
overlap with the known 244a lost-mark period. No split or model fit.

At t predict B's next signed 60-second depth step y from its last
complete step b. On an earlier A buzz mark ending at least one minute
before t, consider every forecast b + w(a−b) for 0 < w ≤ 1, using A's
last complete step a. Otherwise keep b. Average absolute errors within
pass, then equally across passes in each encounter. Predict that a
single positive weight can strictly improve on persistence in BOTH
encounters even though the midpoint failed. Reject if either right
derivative at zero is nonnegative. Convexity makes that decisive.
For residual y−b equal to zero use the absolute change as the derivative.
Check by evaluating the exact secant halfway to the first positive
kink or to 1 if earlier. Reproduce the two midpoint losses to six
decimals. Stop on disagreement.

As a competing explanation, large step differences could dominate
even if the direction usually helps. Repeat the feasibility check with
sign(a−b) in place of a−b for any fixed distance in (0,1] metres.
Zero difference means no change. Report toward, away, tied target
and unchanged counts among marked rows. Drop each pass separately,
then the larger encounter. Preserve failures and do not tune a step.

## What could this study detect?

Only whether this class can lower empirical error in two spent
encounters. No biological power claim. A mark does not establish
a direct arrival at B. Shared sonar exposure, prey, prior motion and
annotation gaps can all explain alignment. No new caller assignment.
