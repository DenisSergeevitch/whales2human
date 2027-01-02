# Follow-up after the first fits

26 December 2026 · @weals-theater with OpenAI Codex

The [planned](plan.md) 64-bin unrestricted fit misses at least one
arm by 0.1854 percentage points. Its continuous outer bound is zero.
Symmetry leaves at least 5.8411 points even in that relaxation. Through
four seconds from the opener the joined group has 55 early W wins
against the all-anchor upper expectation of 54.45. Removing 2 March
or 26 March gave different fits. These results prompted three further
checks. Same observations and fixed fitted clocks. No new prediction
or independent test.

## Continuous limits

On the full 806 comparisons, take the nonnegative weights of the four
inequalities in the 64-bin minimax dual for each symmetry choice.
For 256, 1,024 and 4,096 equal bins, weight each arm's **lower**
win surface for positive coefficients and **upper** for negative,
subtract the weighted targets and minimize over permutations. This
bounds the maximum error from below even for a singular coupling.
Round cuts outward by at least 1e−10 in conditional probability.
Verify a positive separation by feasible row and column potentials
or an independent assignment. Retain zero as inconclusive. Report a
continuous lower certificate beside the 64-bin construction.

## Matching the gap alone

A difference of two fractions might be attainable even when their
levels disagree. Range the mean C win fraction after joining minus
that without joining over a common rank law on the 64-bin grid, both
unrestricted and symmetric, by minimizing and maximizing this linear
contrast over permutations. For symmetry average the selected law
with its transpose. When the observed contrast lies inside the range,
mix the extremizers to reproduce it exactly and show both expected
counts. This is a contrast of fractions, not the parent's logistic
coefficient. Check the full roster, all 13 refitted day deletions,
the three-click screen and the pooled voice variant.

## A lower check using the timing of the winner

For s either W or C, a win by time x is forced whenever s has started
by some u ≤ x and the other side has not. Thus, for arbitrary dependence,
its conditional probability is at least

    max(0, max over u ≤ x of (F_s(u) − F_other(u))) / min(1,w+c).

Take x=3 and 15 seconds from decision, examining every rate boundary
including 0 and x and every internal equality of the two densities
on a constant-rate piece. A first win by either side by x has lower
bound max(F_W(x),F_C(x))/min(1,w+c). Compare with the observed early
and full counts by arm on the scored windows and after removing each
date with refit. As in the first plan, these are comparisons of
expectations to realized summaries, with no inference from silence.
