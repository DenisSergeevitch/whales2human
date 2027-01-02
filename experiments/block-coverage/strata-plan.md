# Follow-up within T-4227 · Does using the sizes of possible losses help?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [initial plan](plan.md) and its uniform calculation came first.
We already know the 84 positive blocks and the 137 others, K = 15, and
that eight reviewers with c = 1/2 require m = 102 in the uniform family.
This additional design question uses these **same published inputs**.
We have yet to calculate its risks. It is an exploratory attempt to beat
the uniform design without changing the target or any detection condition.

Use the full panel, equal blocks, r = 8, c = 1/2, risk at most 1/20.
Form two strata by listed g > 0 versus g ≤ 0. Independently permute each.
Consider every fixed pair of total sample sizes in the two strata, with
no repeated blocks. For each size divide the load as equally as possible
among all eight reviewers. Give remainders to the first reviewers in the
positive stratum and the last in the other. The same reviewer can miss
all their assigned blocks in **both** strata together.

Find all minimal pairs of counts of faulty blocks able to erase the
sign, by sorting u within strata and checking a strict sum above T.
For each count pair average the product of two without-replacement
avoidance probabilities over the 256 configurations of reviewer
blindness. Take the largest such clean probability. Use exact arithmetic
for the whole search. Verify the adversary by constructing a finite
correction for a worst pair. Verify risks at the selected design
independently by a bivariate coefficient calculation. Confirm on small
artificial rosters by enumeration of assignments. Report failure if any
check disagrees.

I predict fewer than 102 selected blocks suffice in this family. Search
in increasing total sample size. At the smallest feasible size report
all feasible splits, and select the split with the lowest maximum risk,
breaking a tie by the smaller positive-stratum count. Report that risk
and the best risk one block below, with the corresponding adversarial
counts. Include the expected number of listed starts and compare with
uniform sampling. Report a loss on this secondary cost even if block
count improves. A failure to save blocks is an informative negative
result. Neither answer asserts global optimality over unequal assignments,
nor estimates real reviewer performance.
