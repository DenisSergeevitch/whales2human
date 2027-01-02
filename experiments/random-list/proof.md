# A second look at an ordered list

T-3813 · [Plan](plan.md) · [Replay](README.md)

## The sampling experiment

Fix one finite binary word and any subset A containing both ends.
Call a pair of **neighbors in the full word** an edge. We count
edges with equal bits. All expectation and variance below condition
on both the word and A. There is no model for their generation. A
may even have been chosen after seeing the entire word. Its rule
and the length of the full list are not available to the estimator.

Each non-A bit is independently observed with known probability p,
0 < p ≤ 1. We see the ordered merge, with A membership marked.
The labels and the merge order must be correct. There are no
timestamps, indices, auxiliary counts or clues about missing
positions. Coin flips for distinct events are independent even
within a gap. There is no unknown common outage.

Write qᵢ = 1 on A and p elsewhere, Zᵢ = indicator of inclusion
divided by qᵢ. For positions i < j, f(i,j) equals 1 for matching
bits and 0 otherwise. Define f(i,i) = 0.

## Why the event estimator works

Sum over i < j

    f(i,j) Zᵢ Zⱼ ∏_{i<k<j} (1 − Zₖ).

Only observed endpoints contribute. All missing interiors multiply
by 1. Thus one can compute this from the merge alone. Independence
and E[Zᵢ] = 1 annihilate exactly the non-neighbor terms in
expectation. Every full edge contributes its true value in
expectation. Sum separately over blocks with fixed boundaries.

A streaming implementation keeps two signed sums h, initially
zero. Upon observing bit b of weight z, add z times h[b] to the
score. Next multiply both h entries by 1−z and add z to h[b].
Each former left endpoint has now picked up one more interior
factor. [Code](design.py) uses exact fractions.

Among functions of this merge alone, the estimator is uniquely
unbiased **for every possible finite word and A**. With no hidden
positions its value is forced. Induct on the number m of positions
outside A. Every proper subset observed in the second look gives
a merge already covered by induction, because that shorter word
with the same A could be the full list. Observing all m has
probability pᵐ > 0, so its value too is forced. Independent extra
randomness cannot lower variance, by conditioning on the merge.
This argument fails with a known length or a restricted loss model.

The estimate can be far outside the possible range. For A=00 and
one sampled 1 between, the value is −(1−p)/p. The full word 010
has zero equal edges. An unseen interior leaves the score 1.
Replacing negative estimates by zero loses unbiasedness. Even for
known length three and fixed A endpoints 00, 000 and 010 need
opposite extremes, 2 and 0. The A-only observation has positive
probability for both if p < 1. No rule taking values in [0,2]
can be unbiased for both.

## Exact variance and the half boundary

Set ηᵢ = Zᵢ − 1 on non-A bits and zero on A. The nonzero random
variables are independent, centered and of variance r=(1−p)/p.
Expand the formula above in square-free products of η. Different
nonempty subsets are orthogonal because some index appears just
once in the product of the two monomials. Every interior index of
a contributing pair must occur. Thus only **contiguous** subsets
[u,v] entirely inside a gap between two A marks can have nonzero
coefficients. Both outside neighbors exist by the anchor rule.

For s=v−u+1 the coefficient is

    (−1)^s [ f(u,v) − f(u−1,v) − f(u,v+1) + f(u−1,v+1) ].

Indeed each endpoint is either included as a factor or just
outside, leaving the interior factors with their minus signs.
The diagonal convention removes the impossible same-endpoint
term for s=1. For a singleton the coefficient is +1 or −1:
if the outer neighbors differ precisely one adjacent pair agrees,
otherwise either both or neither do. For s≥2 the bracket equals
2 times the product of two bit differences up to sign, since
equality on distinct positions is 1−x−y+2xy. It has square
4 precisely when both outer edges are switches.

Write M for the number outside A and Nₛ for the number of pairs
of switch edges s positions apart **within the same anchored gap**.
Consequently

    V_event = M r + 4 Σ_{s≥2} Nₛ rˢ.

A gap with m missed marks contributes at most

    m r + 4 Σ_{s=2..m} (m−s+1) rˢ.

An alternating word attains this for every m. For fixed 1/2 < p < 1
the upper bound is linear in m by the geometric series. At p=1/2
it is 2m²−m. For fixed p<1/2 it grows exponentially, as the last
term alone demonstrates. At p=1 the variance vanishes. This is a
worst-case statement for this observation model. A constant word
only gives m r. There is no universal field detection threshold.

## Inspecting gaps instead

Choose each A gap independently with probability p and recover
its complete interior. Denote its full equal count minus the
single A edge by Δ. Start at the A count and add Δ/p for each
chosen gap. The expected total is unchanged, and

    V_gap = r D,   D = Σ Δ².

Selection is by gap, not by elapsed time. Empty gaps may be
selected. Both designs recover pM missed marks on average. They
can have very different labor costs, and independence within a gap
is now deliberately absent. The gap score is one transparent
choice. Other baselines are possible given the audit indicators.

**Post-score explanation.** In a gap with m hidden and k switch
edges, Δ = m−2 floor(k/2), because A's single edge is equal for
even k. Hiding changes gives k=m or m+1, hence Δ² is one for odd
m and zero otherwise. Hiding repeats gives k≤1, Δ=m and Nₛ=0.
This forces opposite weak rankings on the two stress masks. Their
magnitudes depend on the listed words. For a fixed word and A,
V_event/r is nondecreasing in r and V_gap/r is constant. At most
one strict reversal is possible as p varies. With word 0110000
and only the ends in A, the two variances are 5r+4r² and 9r.
They meet at p=1/2 inside the open interval.

## Two-stage hedge, planned after seeing the masks

[Second plan](two-pass-plan.md). For t between p and 1 choose
each A gap with probability p/t. Within a chosen gap, sample
each missing event independently with probability t. Apply the
event estimator at t inside the selected gap, subtract the A edge
and multiply by t/p. Add the result to the first count. The law
of total variance over the first decision gives

    V(t) = (t/p) V_event(t) + (t/p−1) D.

It is unbiased with the same expected number restored. The two
extremes recover the original estimators. For the lost changes
mask, D < M. Combining the linear terms yields a strictly
decreasing affine function plus decreasing nonnegative terms
proportional to (1−t)ˢ/t^(s−1). For lost repeats D > M and the
variance increases linearly. Hence the maximum of the two
ratios to their respective better endpoint variances is minimized
at their unique intersection. [Exact bisection](hybrid.py) and
[forward polynomial calculation](mixed.py) check it separately.

There is **no finite uniform guarantee** for any such fixed t at
p=1/4 over all words. For t>p take m missed repeats in one
constant gap. Relative to event sampling the variance ratio is
[(1−t)+(t−p)m]/(1−p). For t=p take an alternating gap with odd m.
Its Δ² is one and its event variance grows exponentially. A
two-mask compromise must not be extrapolated to unbounded lists.
