# Why one fewer retained mark can fail

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This is a post hoc lower bound for the [planned experiment](plan.md).
It adapts the separation and degree argument in
[T-4245](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md).
Two steps change. The sign boundary here is quadratic in the gap
operator, and the number of parity checks is twice the old budget.
We first extract the *entire* quadratic power from a limiting
separator. Restricting a polynomial identity to rank-one matrices
then recovers the length obstruction.

Fix r ≥ 2 and n = 2r−1. Even with **2n** exact parity answers there
exist two finite mixtures agreeing at length **N = 3n+4**, one with
both signs of λ and one with positive λ alone. Each has r distinct
visible levels. The proof allows many regimes per level. It gives
existence for all sufficiently small spacings in a subfamily.
It gives no numerical spacing and no small bound on mixture size.

## An open family

Use the basis (1,1)ᵀ, (1,−1)ᵀ. The stationary retained row and
the final column are the first coordinate row and column eᵀ, e.
In this basis set

    Q = diag(1,0),       M = [ u   v ],       C = [ a   x ],
                             [ t   z ]             [ y   d ]

    s = d − xy/(1+a),    R = 2C(I+C)⁻¹,
    F = I−R,             D₁ = R M,            D₀ = R(Q−M).

M and Q−M are the two retained mark operators. The true chain is
P = I−R(I−Q). Its second eigenvalue and the lag-one covariance are

    λ = 1−R₂₂ = (1−s)/(1+s),       h = vt.

At a = 3/5, s = 1, u = 1/2, with x,y,v,t,z zero, R is diag(3/4,1).
In the physical state basis every entry of F is 1/8, and every
entry of each D is 3/16. In particular P is stochastic and strictly
positive. On a sufficiently small common open box in
(a,x,y,s,u,v,t,z), these physical matrices stay strictly positive,
I+C and R stay invertible, and 1+a and 1+s stay positive. Row sums
of P stay one because Q fixes the ones vector. The maximum row sum
of F stays below one. Thus retention is eventual, C is exactly
(I+F)⁻¹(I−F), and Q has its unique stationary law. Remove the two
hyperplanes v = 0 and t = 0 to keep every regime visible. Both
signs of h remain possible. The coordinate change between s and d
is invertible on this open family.

## The finite observation vector

For each retained word of length N, every set of at most 2n
distinct interior gaps and every joint parity pattern there, take
the probability of that word and those answers. Call the resulting
finite vector Y. In a product of the N mark operators, the answer
at a gap inserts (I+C)/2 or (I−C)/2 before the next mark. Thus
each coordinate is a polynomial in the entries of C and M, of
total degree at most 2n in C. Write V for the finite-dimensional
real span of these polynomials and the constant 1.

This vector also covers adaptive rules. Fix any external random
seed. Given a whole marked word, each consistent transcript asks
for the answers at precisely its visited positions. Its probability
with that word is one coordinate, including when a position is
queried twice and the same answer repeated. Inconsistent transcripts
have probability zero. Summing and averaging preserve equality.
Shorter observations follow by marginalizing.

## If there were arbitrarily close separable levels

Take the n+1 values

    sᵢ = 1 + (1−2i)δ,       i = 0,…,n,

for positive δ small enough that they all lie in the box. They
are strictly descending. Only i = 0 has negative λ. Let Eδ be the
vectors from finite mixtures on the even indices and Oδ those from
the odd indices, with positive mass on every index in the relevant
set. Allow arbitrary admissible nuisance variation within each
index. Both sets are nonempty and convex. Every even-index mixture
has both signs since it includes i = 0 and 2. Every odd-index
mixture has only positive λ.

Suppose the two sets were disjoint for a sequence δ tending to
zero. For each such δ an affine functional separates them weakly,
strictly somewhere. Here are details because the sets need not
be closed. Their convex difference Eδ−Oδ omits zero. If its
closure omits zero, the point of that compact closure nearest zero
gives strict separation by taking inner products. Otherwise zero
lies on the relative boundary of the closure. Indeed a relative
interior ball would contain a simplex of full relative dimension
with zero strictly inside. Its vertices could be approximated by
points of Eδ−Oδ still enclosing zero, contradicting convexity.
Relative dimension zero in this case would itself force the
difference set to be {0}. At a relative boundary point a supporting
hyperplane within the affine hull gives a linear functional
nonnegative on the difference, positive somewhere. Extend it to
the ambient space. In either case choose a threshold between the
supremum on Oδ and the infimum on Eδ.

Subtract the threshold to obtain a polynomial pδ in V. It has sign
≥ 0 on each even component and ≤ 0 on each odd component. An
individual component need only lie in the closure of its mixture
set, since the total mass on the other required levels can tend
to zero. Strict separation somewhere makes pδ a nonzero polynomial.
Normalize its **ordinary monomial coefficients** in the independent
entries of C and M to Euclidean norm one. A redundant vector of
coefficients of Y would not do. Along a subsequence pδ converges
coefficientwise to a norm-one polynomial p in V, since this is a
linear subspace of a finite-dimensional coefficient space.

## The quadratic must divide n times

Fix θ = (a,x,y,u,v,t,z) in the allowed open set. Substitute
d = s+xy/(1+a) into pδ and divide the resulting polynomial in s
by the monic product of (s−sᵢ) over i = 0,…,n. The quotient has
degree at most n−1, the remainder degree at most n. Both converge
coefficientwise, since division by a fixed-degree monic polynomial
is continuous in its coefficients. The remainder is

    Σᵢ αᵢ ∏_{k≠i}(s−sₖ),       αᵢ = pδ(θ,sᵢ) / ∏_{k≠i}(sᵢ−sₖ).

The denominator has sign (−1)ⁱ, so all αᵢ are nonnegative.
Their sum is the leading coefficient at degree n of the remainder
and converges to some c(θ) ≥ 0. Hence each αᵢ stays bounded.
Every monic product in the sum tends to (s−1)ⁿ. For this θ the
limit polynomial therefore has the form

    p(θ,s) = (s−1)ⁿ [c(θ) + (s−1) times a polynomial in s].

The coefficients of powers 0 through n−1 about s = 1 are rational
functions of θ. They vanish on a nonempty open set, so vanish
identically after clearing denominators. In the fraction field of
the polynomial ring in θ this gives divisibility in d by the nth
power of

    G = (1+a)(d−1) − xy = (1+a)(s−1).

Viewed as a polynomial in d, G is primitive. Its coefficients
1+a and −(1+a)−xy have no common nonconstant factor. Gauss's lemma
therefore gives that same divisibility in the original polynomial
ring, with no denominator. G has total C-degree two and p has
C-degree at most 2n. Degrees in this group of variables add under
nonzero products. Consequently

    p = Gⁿ W(M),          W is a nonzero polynomial.

In particular no C-dependent factor remains. Since
c(θ) = (1+a)ⁿ W(M), W is nonnegative throughout the allowed
M-box off the removed hyperplanes, hence on the entire box by
continuity. It may vanish at many points. It cannot vanish
identically because p has norm one.

## Rank one recovers a degree-n word identity

All remaining substitutions concern a polynomial identity.
They may fall outside the stochastic model. Take C of rank one
and replace C by ρC. Then

    G(ρC) = −1 + ρ(d−a) + ρ²(ad−xy) = −1 + ρ(d−a).

Take the coefficient of ρⁿ and also the part homogeneous of
ordinary degree m in M. Write Wₘ for that part of W. Then

    (d−a)ⁿ Wₘ(M) = a fixed linear combination of eᵀ word e.

Each word on the right has m copies of M and N−m of Q, plus
exactly n C factors in distinct interior gaps between those N
marks. Indeed expand every Q−M and every answer factor, then
collect the two degrees. The same coefficients work for **all**
rank-one C. The constant in V makes no contribution.

Set C = diag(0,1). A nonzero coordinate path from 1 back to 1
visits coordinate 2. Each excursion there costs one switch each way,
a factor h = vt. Between two C factors within the same excursion
there is at least one mark. At coordinate 2 only M can supply that
mark and stay there, contributing z. Thus an excursion with l ≥ 1
C factors costs at least h and l−1 copies of z. Additional stays
at coordinate 1 contribute 1 or u. It follows for every Wₘ, and
therefore W, that it is a polynomial in (u,h,z), divisible by h,
and each monomial has degree at least n in (h,z) together.

For each u near 1/2, h and z vary independently near zero with
both signs. Fix a small nonzero t and take v = h/t. Nonnegativity
on that neighborhood and vanishing at h = 0 force the coefficient
of h to vanish identically as a polynomial in u,z. Thus h² divides
W. Also the entire part of degree n in (h,z) vanishes. Otherwise
it would change sign along opposite small rays at some such u,
since n is odd and all lower parts vanish. Both conclusions pass
to each Wₘ by collecting weighted degrees with u,z of weight one
and h of weight two. We did not assume Wₘ individually nonnegative.

## Counting marks

Choose any nonzero Wₘ. Write Wₘ = h² U. Every monomial of U has
degree at least n−1 in (h,z). Change to coordinates

    S = u+z,     T = uz−h,     z = z,
    u = S−z,     h = z(S−z)−T.

This invertible polynomial change preserves weights with S,z of
weight one and T of weight two. The ideals (h,z) and (T,z) agree.
For every monomial Sᵏ Tⁱ zʲ of U,

    i+j ≥ n−1,          m = 4+k+2i+j.

At fixed S,T the factor h² is monic of degree four in z. Thus
σ = deg_z Wₘ = 4+deg_z U ≥ 4+j, which gives

    m + σ ≥ 8 + 2(n−1) = 2n+6.

Finally let H have rows (1,ξ), (0,1). In the rank-one identity
replace M,C by H M H⁻¹, H C H⁻¹, keeping Q fixed. Rank one is
preserved. Take C with only its (2,1) entry equal to one, all
others zero. Then d−a becomes −2ξ. The trace S and determinant T
of M stay fixed, and z becomes z−ξt. Choose S,T where the leading
coefficient of Wₘ in z is nonzero and t = 1. This is possible
by taking u = S−z and v = uz−T. The left side now has degree
exactly n+σ in ξ.

On the right, move the conjugations to the fixed factors. The
initial row eᵀ H is affine, H⁻¹ e is constant and each H⁻¹ Q H
has rows (1,ξ), (0,0), hence is affine. All other letters are
fixed. The degree is at most N−m+1. Therefore

    n+σ ≤ N−m+1,          N ≥ n+m+σ−1 ≥ 3n+5.

This contradicts N = 3n+4. Thus for every sufficiently small
positive δ the two actual convex sets intersect. By definition
their common vector comes from finite mixtures with positive mass
on every specified level. No limiting or invisible component is
needed. The conclusion concerns exact population probabilities
with the fixed check budget and unrestricted nuisance variation
within visible levels.
