# Two copies of a word suffice in 3n+5 marks

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This is a post hoc shortening of the [planned determinant approach](plan.md).
It uses the same visibility condition and three scores as
[T-4245](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md).
For at most r ≥ 2 distinct visible levels, put n = 2r−1. Use **one
window**, with at most 2n parity checks. The two copies below occupy
different parts of that window. Their scores must be multiplied
before averaging across regimes.

## Observed letters

Write R = I−F, M = R⁻¹D₁, Q = R⁻¹(D₀+D₁), w Q = w and w 1 = 1.
For each score X, 1−X, 2X−1 of the binary mark X, let A be its
operator M, Q−M, 2M−Q respectively. A consumes one retained mark
with that score, Q one with unit score, I none. B = I−Q denotes a
difference of two choices.

A factor C = (I+F)⁻¹R immediately before a consumed mark requests
parity at the gap before that mark. Multiply by +1 for even and −1
for odd. Indeed the signed transfer for label x is

    Σ_{k≥0} (−1)ᵏ Fᵏ Dₓ = (I+F)⁻¹ Dₓ = C R⁻¹ Dₓ.

Eventual retention makes the series converge. Define

    K = I+C,      L = I−C+2CQ,      Δ = L−K = −2CB.

K = 2(I+F)⁻¹ and L = K P since P = I−RB. Thus det K > 0 and
det L = λ det K. For positivity, det(I+F) is positive by continuity
from I along I+tF, 0 ≤ t ≤ 1, since the spectral radius of F is
less than one. The second eigenvalue of any stochastic two-state
matrix is its determinant.

## A determinant inside one probability

Use the basis with first column 1 and second column annihilated
by w. Then Q = diag(1,q), B = diag(0,b) with b = 1−q > 0 by
uniqueness of the stationary retained law. Write

    h_A = w A² 1 − (w A 1)² = A₁₂ A₂₁.

For **any** two by two matrix U,

    w A B ( U B A U A − U A B A U ) B A 1
        = b³ h_A² det U.                                      (1)

The outer factors select entry 22 with multiplier b² h_A.
The middle entry is

    b [ U₂₂ (A U A)₂₂ − (U A)₂₂ (A U)₂₂ ] = b h_A det U,

by expanding the determinant. No inverse or eigenvector of U or
A is needed.

For j = 0,…,n take U with n slots separated by n−1 A factors,

    U = X₁ A X₂ A … A Xₙ,       Xᵢ = L for i ≤ j, K otherwise.

Then (1) is

    b³ h_A² det(A)^(n−1) det(K)^n λ^j.                        (2)

The multiplier of λ^j is independent of j and nonnegative since
n−1 is even. Summing the three choices gives positive weight
precisely when h = h_M ≠ 0. Indeed the three h_A values are h,h,4h.
If all determinants vanished, det(M+sQ) would have roots 0,−1,−1/2.
Its quadratic, linear and constant coefficients are q, M₂₂+qM₁₁
and det M. Their simultaneous vanishing forces h = 0. This covers
singular mark operators and q = 0.

## Paying for only one extra mark per pair of slots

Directly expanding both L factors in a pair might use two extra
Q marks. Replace Xᵢ at i ≤ j by K+tᵢΔ, using a distinct indeterminate
for each slot and the same tᵢ in both copies. The right side of
(1) is affine in *each* tᵢ separately. Indeed Δ has rank at most
one, so det(K+tᵢΔ) has no quadratic term. Consequently the sum of
all terms carrying any tᵢ² vanishes identically, even when other
slots vary. Omit those terms and set every tᵢ to one.

Equivalently the two copies use (K,K) at every denominator slot.
At a numerator slot sum (K,K), (Δ,K) and (K,Δ). In the following
table a blank operation is I. The integer coefficients combine
identical pairs before joining slots.

| First | Second | Numerator | Denominator |
| --- | --- | ---: | ---: |
| I | I | 1 | 1 |
| C | I | −1 | 1 |
| I | C | −1 | 1 |
| C | C | −3 | 1 |
| CQ | I | 2 | 0 |
| I | CQ | 2 | 0 |
| CQ | C | 2 | 0 |
| C | CQ | 2 | 0 |

At most one Q in a pair. The two copies have 2(n−1) separating
marks altogether. Outside them each term of (1) has four A and
three B, costing at most seven marks. Thus every term fits in
2n+j+5 ≤ **3n+5** marks. The first A precedes any check.
Successive slots are separated by an A, as are the two copies.
Both terms end in A. A standalone C at a slot boundary always
has a following consumed mark even when B contributes I.
A CQ checks just before that Q. All requested gaps are distinct,
interior and at most 2n in number. Ignore unused trailing marks.

For one implementation, sample a complete term before seeing the
window with probability proportional to the absolute coefficient.
Use all three score choices, the two middle terms in (1), the three
B expansions and the paired table. Multiply the observed scores
and parity signs by the coefficient sign and by

    48 × 14^j × 4^(n−j).

This bounds the absolute single-window score. The expectation is
the sum of (2) over A. The construction uses no regime parameters.
Large bounds leave open the practical precision of these estimates.

## Reading the levels

The population expectations m₀,…,m_n are moments of a positive
measure on the visible λ values. For H = (m_{i+k}) indexed from
0 to r−1, the rank d is the number of atoms by Vandermonde
factorization. Rank zero means no visible mass. Otherwise take
the leading d by d block of H and its shift (m_{i+k+1}).
The common square Vandermonde factors are invertible. Therefore
the generalized eigenvalues of the shifted block relative to the
first are the distinct visible λ values. Negative and positive
values give the two strict signs, zero is neutral. Identification
of these levels does not give the original regime probabilities.

## Exact check

Run `python3 -I -B compact.py` here with Python 3.12 and compare
with [compact.txt](compact.txt). [The code](compact.py) uses the
original physical coordinates. It first obtains the even transfer
as (I−F²)⁻¹Dₓ, and the odd one by prefixing one F. A signed check
uses their difference on a consumed mark. It forms pairs of word
pieces by tensor products, then joins their adjacent indices with
the intervening matrix before taking the expectation. For example
joining U⊗V with Y returns U Y V. This calculation includes the
dependence of both pieces on one retained path.

All 4,590 equalities for n = 3, 5 and 7 hold across 85 synthetic
laws, three scores and every j. There are 1,371 nonzero scores.
The laws include 27 negative, 32 zero and 26 positive covariances.
In 26 cases only the third score has positive weight. A separate
literal expansion checks all placements for n = 3 and 5. At j = n
the maximum lengths are 14 and 20, with 579 and 22,376 distinct
gap sets in the expansions before combining full words. These are
counts for this implementation. The [lower bound](length.md)
concerns window length at the check budget.
