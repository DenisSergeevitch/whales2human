# Could short patches or repeated individuals account for the order excess?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc challenges**, written after the [main test](plan.md) yielded
894 agreements versus 851.544427 expected (two-sided p = .02419).
Omitting any one individual preserved the sign, but W005 contributed
18.859 of 42.456 extra agreements. Holding the first and last labels
and prior vertical direction counts fixed still left an excess of 2.08
percentage points. No local patch, lag-two or coupled score seen yet.
Same sources, order, gap rules and scored edges as in the main test.

## Local composition

The first test treats any classified slot in a dive as interchangeable
with any other. Instead split each dive into blocks of four consecutive
**listed** events including gaps, from the start. Four is a short span
allowing two of each label. Permute only the classified labels within
each block, preserving gap positions. Count all original edges including
between blocks. Retain the final short block. Repeat with one, two and
three initial events set aside as their own first block, then groups
of four as before. The offset is common to all dives in each calculation.

For each of these four comparisons, enumerate block orders with equal
probabilities, carrying the last label from one block to the next.
Combine dives independently. Report the exact mean and the same
two-sided tail rule as before, all four rows. If any alignment gives
p > .05 or reverses the residual sign, the observed excess has not
cleared this short-patch challenge. This diagnostic cannot reveal the
real boundaries or identify a causal effect. Local conditioning may
itself remove memory. No change to the primary decision.

Separately take every overlapping triple of consecutive classified
events with no gap. Compare agreement on its two internal edges (mean
of both indicators) to agreement of its endpoints. Report the difference
averaged over triples and the range omitting one individual. A preference
for the immediate neighbour predicts a positive difference. Descriptive,
no second chance to pass.

## Dependence without a change in any dive's null distribution

For each individual, with probability e draw **one** uniform number on
[0,1) and use it as a common quantile of the agreement count in *each*
of that individual's dives. Use the first count whose cumulative mass
strictly exceeds it. Given a count, allocate uniformly within its ties.
Otherwise use independent allocations as in the first plan. Individuals
are independent in this example. Evaluate e = 0, .05, .10 and 1 by
exact interval lengths between sorted cumulative probabilities. Report
the original two-sided tail applied to the resulting joint distribution
at each setting. Each separate dive still has the exact same uniform
law. If any setting gives p > .05, separate uniformity alone cannot
justify the original evidence threshold. This is a sensitivity example,
not a dependence estimate. Do not combine with the local block models.
