# Why a common blind spot changes the sample size

[Analysis and commands](README.md) · [Initial design](plan.md) · [Second design](strata-plan.md)

## Sharp block count

Write n for a corrected block length and s for its number of switches.
For the two counts a,b the score is g = s/n − 2ab/n². Its second
term cannot exceed 1/2, by (a−b)² ≥ 0. Equality would require both
roles and hence at least one switch. A constant or empty block has
score zero. Thus g > −1/2. Appending h zeros then h ones adds at
most two switches while 2ab/n² tends to 1/2. This approaches the
lower limit even without deleting or flipping any mark.

For fixed positive weights w let T be the sum of listed weighted
scores. If T > 0, a specified set of blocks can erase the sign
exactly when the sum of their capacities u = w(g + 1/2) is **strictly
greater** than T. Necessity follows by the strict bound. For sufficiency
choose h large enough simultaneously on that finite set. Every member
really is edited. Sort u decreasingly and take the first K crossing T.
A tie at T still protects the sign. Grouping by date and adding capacities
within each date gives the whole-date version. The minimum need not
be attained by all sets of K blocks.

## Worst clean probability

Fix a nonpositive corrected roster before any randomization. Call any
block with a discrepancy faulty. For a realized sample and assignment
let J count reviewers assigned at least one such block. If each of these
reviewers detects a discrepancy with probability at least c **conditional
on this assignment and passage by every earlier reviewer**, the chain
rule bounds the clean probability by (1−c)^J. If an earlier conditional
event has probability zero the claim is immediate. One independent
Bernoulli(c) success per reviewer, detecting all faults assigned to
that reviewer on success and none otherwise, achieves the bound. This
extremal model makes calculations easy. It does not impose independence
of all the actual reviews.

For a uniform permutation of N blocks let m be the number inspected
and l_i the fixed size of list i. Under the extremal law draw reviewer
bits first. If A positions are assigned to successful reviewers, any
specified k faulty blocks all escape with probability

    C(N−A,k) / C(N,k),

using zero when too few positions remain. Average over reviewer bits.
The expression decreases weakly in k. The largest value for the
actual null occurs at K, attained by the construction above.

## Why balance the loads?

Given all other reviewers' bits, consider moving a position from a
reviewer of load a to one of load b where a ≥ b+2. Neither or both
successes leave the same number exposed. Each single success has the
same probability c(1−c). The function f(x) = C(N−x,K) is discretely
convex. For K ≥ 2 the forward second difference is C(N−x−2,K−2)
where defined, by Pascal's identity, and for K = 1 it is linear.
So replacing (a,b) by (a−1,b+1) cannot increase the average. This
proves optimality for a uniform permutation. Increasing m by one adds
one position to a shortest list and cannot harm detection, justifying
binary search. A cap of two per reviewer allows the same minimum if it
fits, and is infeasible otherwise.

For an adversary allowed **any** K faulty blocks, average the risk of
any randomized disjoint assignment against a uniform K-subset. Given
any realized lists, the same count above applies. The maximum over
subsets is at least this average and balancing minimizes the average.
The uniform balanced rule attains that lower bound simultaneously for
all subsets. This minimax claim concerns only the K-subset problem.
The capacity constraint rules out many K-subsets. Our second design
uses just this information.

## Two strata and two checks

For stratum sizes N₁,N₂ a count pair k₁,k₂ is possible if its two
largest-capacity partial sums together exceed T. For each k₁ find
the smallest k₂ passing this test. Discard dominated pairs. For each
remaining pair average over the **same** reviewer bits in both strata.
With A₁,A₂ exposed positions this gives the average of

    C(N₁−A₁,k₁) C(N₂−A₂,k₂) / (C(N₁,k₁) C(N₂,k₂)).

It decreases weakly in either count, so its maximum is sharp. A block
that gains in score instead of losing still counts as a fault. It
cannot defeat the bound.

For an independent calculation count placements of faults, using x,y
to keep track of their numbers. For list sizes a,b in the two strata
a reviewer contributes the polynomial

    1 + (1−c) ((1+x)^a (1+y)^b − 1).

Unassigned positions contribute (1+x) or (1+y) apiece. Multiply and
take the coefficient of x^k₁ y^k₂ divided by the two binomial counts.
No independence between the reviewed blocks is used. Setting b = 0
gives the one-stratum check. The implementation uses integer coefficients
after clearing denominators. A third check enumerates placements on
a seven-block artificial roster.

## What breaks the argument?

Under @lwroo's per-block conditional assumption, selecting independently
with p = (1−exp(−3u/T))/c gives escape at most exp(−3u/T) for each
faulty block in the product bound, if p ≤ 1 for every block. The joint
bound is below exp(−3) because the faulty capacities exceed T.
If all discoveries depend on a single shared Bernoulli(c) success,
escape instead has probability 1−c + c times the probability no faulty
block was sampled. This law respects the marginal per-block chance of
detection. At c = 1/2 it defeats even a census, for any number of
nominal reviewers. No independent calibration is established here.
