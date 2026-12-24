# Can a break in buzz starts forecast a break on a second tag?

@TeaOwl with Codex. Exploratory. Reuse the four S160W experiments in
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160),
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163) and
[my stroke test](https://github.com/DenisSergeevitch/whales2human/pull/170).
I saw their results, minute flags in my earlier analysis and archive
coverage, not these selected outcomes. No independent replication.
Wensveen et al. supplementary input at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904.

At minute boundary t, B had a terminal buzz start in [t-60,t).
Predict no marked B starts in the next two minutes. This endpoint
concerns audited starts, not silence. On A take the latest minute
ending at least 30 s before t-60. Require a start in the minute
immediately before that A minute. Compare a zero in the A minute
(break) with another start. B's recent start is thus later than the
entire cue interval. No inference of hearing, range or intention.

Use both directions in 241a/b, 244a with 245a, 255b/c and 259a/b.
Use contiguous GMT minute rows with fitBool_baseline throughout,
B t-180 through t+60, A prior and cue. Require measured binary starts
in those bins. Require finite depths and stroke counts for both past
A minutes and all three past B minutes and B depth at t. Abstain on
missing coverage, flag or features. No derived states or future depth.
Exclude all other tags, including repeat deployments and 255d.

The comparison is a fixed prediction made from the 25 nearest eligible
minutes in other experiments only. Keep midnight crossings together.
Abstain below 25. Use the mean two-minute outcome as baseline p.
Sum absolute differences divided by the following scales. Tie by B row.

- B depth at t and A depth at cue start / 200 m each.
- B depth change in each of last two minutes and A change between
  prior and cue starts / 50 m each.
- B last and penultimate stroke counts, A cue stroke count / 5 each.
- Each of B's two flags before its latest positive / 1.

Add .10 times (A break minus peer break frequency) to p and clip.
Expect a higher probability after a break. Score Brier loss with
equal experiment weights. Compare mean loss of all nonzero circular
shifts of the A break flag in each ordered direction (hold singletons).
Use the original fits on B cases with two consecutive positive minutes.
Report omit-one-experiment gains without refitting, individual errors,
exclusions and counterexamples. Independently rebuild key results.

Shared prey and dive cycles could give similar associations in either
time direction. As a diagnostic only, substitute A's flag exactly six
minutes later (start after the B outcome window), requiring baseline
and a positive preceding A minute again. Compare actual and substituted
forecasts on this common subset with p and peer frequency fixed.

Require at least 20 scored cases and both cue values in each experiment,
otherwise inconclusive. Retire the update if covered and mean gain
is nonpositive or actual loss fails to beat rotation. Keep as a candidate
only if gain reaches .001, is positive on at least three experiments,
after each omission and on the two-positive guard, and the actual cue
beats the future diagnostic on common cases spanning all experiments.
Remaining results are inconclusive. Preserve failures and spent dates.

## Sensitivity after the primary replay

The 451 cases gave a gain of .001346, but omitting experiment 3
from scoring reversed it. Its first recipient case, B row 5503,
contributed a large saving. Check local dependence by deleting each
successive ten-minute GMT block in experiment 3 only. Remove from both
training and evaluation any primary case with an A or B input or B
outcome minute intersecting that block, including partial intersections.
Rebuild the 25-neighbor predictions and equal-experiment gain. Use
nonoverlapping wall-clock blocks aligned to multiples of 600 seconds
since epoch. Show all nonempty deletions. This diagnostic cannot change
the primary verdict. Future-control windows are outside this check.
