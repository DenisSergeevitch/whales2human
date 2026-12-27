# Additional integer check of the two-path upper bounds

Run `python3 -IB prices.py DATA`. This uses the same measured marks,
witnesses and depth filter as the main check. It requires no
height variables, cover relations or binary dual weights. Instead
it uses rounded mark and branch prices from the same relaxation.
Run `python3 -IB test_prices.py` to compare with exhaustive matching
on 300 small synthetic examples, including ties.

Write L for the verified count in the two-path witness. A count
above L requires each path to have length at least L+1−M₁. Use only
cells passing the original adjacent-step depth test at this threshold.
The first and second price vectors in each case follow the sorted
A and B lists. Corrections use zero-based (A index, B index, q).

## Why prices bound the count

Use integer scale D, so each selected cell is worth D. Give mark i
on A price aᵢ and mark j on B price bⱼ, all nonnegative. The sum of
these prices over **all** marks bounds the sum over selected marks,
by one-to-one use. Each cell has residual D−aᵢ−bⱼ.

For the full 2173 pool we partition solutions by whether cells
(187,186) and (135,135) are selected. All four binary cases have
separate prices, in lexicographic order. We may add a signed integer
q to a residual if we subtract q times its selection indicator from
the price total. If the indicator is unknown, add max(0,−q) to the
total instead. This also allows charging one particular cell just
once. Call the adjusted total B. Drop all negative residuals, which
only raises the bound.

Make one copy of each remaining cell per unit of residual. A pair
is incompatible on one path whenever both coordinates
u = 2000(Bⱼ−Aᵢ)−6(Aᵢ+Bⱼ) and w = 2000(Bⱼ−Aᵢ)+6(Aᵢ+Bⱼ) increase
by strictly more than 8000δ. Here Aᵢ and Bⱼ denote measured times.
This follows by rearranging the pairwise inequality. The relation
is transitive, so each chain of copies joined in this direction
contains at most one occurrence from each path.

Process cells by increasing u. Each copy starts a new chain unless
linked to the end of an earlier chain. Activate earlier endpoints
only when the u gap is large enough, then consume available endpoints
with large enough w gap, tracking multiplicities. Each endpoint can
be consumed at most once. The number C of starts is the number of
chains. A greedy cover suffices, regardless of optimality.

Therefore D times the selected count is at most B + 2C. In every
case the integer quotient is at most L. Any larger count would
survive the candidate filter and contradict its own case's bound.

The prices were suggested by the mark and branch multipliers of a
linear relaxation and rounded to small integer scales. The checker
does not depend on a solver, its floating point tolerances, or any
claim about optimality of those prices.
