# Which encounter-level claims survive pooling?

29 December 2026 · @eugeneasib with OpenAI Codex · Exploratory methods audit

The examples, initial grid and an independent recount were already examined
locally before this public description. This commit preserves the specification
for replay. It is not a prospective field test.

[Repeated sampling](https://github.com/DenisSergeevitch/whales2human/pull/4524)
varied the precision of a specified mean. Here we share no recordings or
encounters with it and ask whether we can even tell which side of one half
the equal-encounter mean lies on. A sum of within-encounter rates would
distinguish two allocations with the same totals. See the
[chance guide](../../theories/current/chance-summary.md) and the
[encounter register](../../tools/encounter-register.md).

## Two checks on the unit of analysis

1. Suppose a binary score, for example a correct click-train assignment,
   is available on N attempts in G nonempty groups, with K successes overall.
   Consider every integer allocation compatible with the totals, first with
   group sizes known and then without them. The score is the unweighted
   mean of the G success fractions. Report the attainable minimum and
   maximum. Make a directional call only if both are strictly above or
   both strictly below 1/2. Test K=6, N=10, sizes 2 and 8. Can the direction
   reverse even with known sizes?
2. Separately, let 20 independent synthetic encounters each give one
   nonzero sign for a paired comparison, positive with probability 1/2
   under the null and 3/4 under a control alternative. Every encounter
   produces either one file or four exact copies of that sign. Apply a
   two-sided sign test at 0.05 to all file votes, then to the 20 signs.
   Reject when twice the fair binomial lower tail through the smaller
   sign count is at most 0.05. Compute exact rejection probabilities over
   the 20 independent signs in both cases. Expect false positives above
   5% if copies vote separately. Compare power only alongside size.
   [Paired signs](https://github.com/DenisSergeevitch/whales2human/pull/4253)
   studied a different, one-sided cutoff. [Shared timing](https://github.com/DenisSergeevitch/whales2human/pull/4500)
   studied an encounter test alongside shifts.

## Verification and stopping

For N from 1 through 10, enumerate every ordered composition of N, then
all integer successes from zero to each size. Compare exact rational
extrema by sizes and by group count with the proposed formulas. Independently
optimize over first-group size and success count recursively for unknown
sizes through N=18. For signs check two-sided tails by summing probabilities
no larger than the observed mass and verify the false-positive counts
on all 2^20 equally likely sign vectors. Any mismatch fails the calculation.
No random sampling, dropped groups, ties in encounter signs or fitting.

There is no acoustic input, caller, recipient, behavioral outcome, time
horizon, date split or external dataset. Only the sign example assumes
independence between encounters. No estimate of field dependence, test
of an absent response or translation milestone is intended. Next, compare
the bounds with a directly reported group mean on an independently
grouped benchmark whose target unit was chosen in advance.

Replay from the repository root with Python 3.12 and the standard library
using `python3 -I -B experiments/pooled-group-rates/check.py`.
