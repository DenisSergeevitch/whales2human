# Which quantity can anonymous reviews identify?

T-4306 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Result and commands](README.md) · [Plan](plan.md) · [Follow-up](dependence-plan.md)

## Population ambiguity

One yes says at least one start is missing at this location. Write
u for its probability. Assume u ∈ [0,e] or [1−e,1] with 0<e<1/2.
Only the latter locations are affected. Put x=2u−1, a=1−2e,
D=[−1,−a] ∪ [a,1] and f(x)=sign(x). The fraction affected is
q=(1+E[f])/2. A fresh draw gives a count i of yes answers in
k conditionally independent trials at the same u. The population
probabilities are the integrals of the Bernstein polynomials

    B_i(u) = binom(k,i) u^i (1−u)^(k−i),    i=0,…,k.

These span every polynomial of degree ≤k. For example, the
jth falling factorial of the count divided by that of k has
expectation u^j. Thus two mixing laws give identical count
probabilities exactly when they match all moments through k.

Let E_k be the best uniform error of degree ≤k for f on D. The
**largest possible difference of q between two indistinguishable
laws is E_k**. Integrating a common
polynomial approximation under the two laws gives the upper bound
because the 1/2 in q cancels the two errors. Here is a finite
argument for attainment.

A minimizer p exists. Coefficients of approximants with bounded
error are bounded by interpolation at k+1 fixed distinct points.
The error is positive since no polynomial can be constant with
different values on two intervals. At all points of maximum
absolute error take the vector

    sign(f(x)−p(x)) (1,x,…,x^k).

Its convex hull contains zero. Otherwise the closest point of this
compact convex hull to zero defines a polynomial direction with
strictly positive signed value at all those points. Adding a small
positive multiple improves p on a neighborhood of the extreme set
and cannot reach the old maximum on the compact remainder. The
compactness used here follows by eliminating affinely dependent
vectors from each convex combination until at most k+2 remain.

A convex combination giving zero defines signed masses by applying
the displayed signs. They annihilate degrees 0 through k. Positive
and negative parts have equal mass 1/2. Doubling them separately
gives probability laws. The integral of f against the signed masses
is E_k, since p integrates to zero. The q difference of the two
laws is therefore E_k. The theorem concerns arbitrary mixtures.
On a fixed finite roster with specified equally weighted slots,
some mixture weights might not be attainable. All upper guarantees
below remain valid for that roster.

For background see [Eremenko and Yuditskii on uniform sign approximation](https://arxiv.org/abs/math/0604324),
[Wu and Yang on moment matching](https://arxiv.org/abs/1504.01227)
and [Vinayak et al. on estimating populations from binomial counts](https://proceedings.mlr.press/v97/vinayak19a.html).
This elementary duality is a mathematical tool. Our question is
the price of using reviews on independent locations versus repeats,
including a bound for one specified roster.

## Odd polynomials and the first four cases

Replacing p by (p(x)−p(−x))/2 cannot increase the error. Hence
E_{2j}=E_{2j−1}. The best linear polynomial is 2x/(1+a) with
error (1−a)/(1+a). The endpoints on [a,1] give opposite errors.
For the cubic use

    m = a+a²,   c = sqrt((1+m)/3),   M = 2c³,
    p(x) = 2 ((1+m)x−x³)/(m+M),      E₃ = (M−m)/(M+m).

On [a,1] the numerator before scaling takes the value m at both
endpoints and peaks at c, where it is M. A strict improvement by
another odd cubic would force their difference to have at least
two distinct positive roots by the alternating errors. A nonzero
odd cubic has at most one. For the linear formula use the same
argument with two opposite errors and no positive roots.

At e=1/5 the first two ambiguities are 1/4 and the next two about
0.0476975. These can be large despite precise population counts.
Repeated inspections on the same slot beyond the assigned k,
linked observations at multiple slots, or a known finite list of
rates are different experiments.

## One-sided finite-sample guarantee

Give i yes answers a sign score z_i, allowed to be negative or
larger than one. Its expected value at u is p(x)=Σ z_i B_i(u).
Set E=max_D |p−f|, R=max_i |z_i|, g=sqrt(6/m) for m independent
draws. Use Y=(1+z_i)/2 and the limit

    U = clip(mean(Y) + (E+g R)/2, 0, 1).

The absolute bias of mean(Y) is ≤ E/2. Each Y has range length
at most R. The bounded-variable tail bound gives

    Pr(q > U) ≤ exp(−3) < 0.05,    Pr(U > q+E+gR) ≤ exp(−3).

For completeness, the log moment generating function of a centered
variable on an interval of length R has value and first derivative
zero at zero and second derivative equal to the variance under
exponential tilting. That variance is ≤ R²/4 because squared
distance from the midpoint is at most R²/4. Integration bounds the
log moment generating function by t²R²/8. Multiply across m
independent draws and apply Markov's inequality at t=4s/R² for
the mean's deviation s>0. This gives exp(−2ms²/R²) on each
side. Take s=gR/2. The R=0 case is deterministic. This is the
usual [Hoeffding bound](https://doi.org/10.1080/01621459.1963.10500830).

These claims are **separate**. A union bound for simultaneous
containment gives probability at least 1−2 exp(−3). A false
certificate of q below a fixed threshold needs only the first
tail. When q itself is small, assurance that U clears that threshold
uses only the second. Fixed score selection must precede the data.
Clipping individual scores before averaging changes the bias.

Comparing W=E+gR is a design convention. This optimizes a sufficient
bound using bounded averages. Other procedures may improve on it.
Even so, a nonmonotone score can improve substantially on every
monotone score. Reflection with sign reversal leaves E and R
unchanged. Averaging the score with its reflection can only improve
either bound. This proves that searching antisymmetric scores loses
nothing, and preserves monotonicity when that is required.


## Why monotone scores lose

For an antisymmetric score set d=ceil(k/2) and c_j=z_{k−j} for
0≤j<d. On an affected slot write r=1−u. The expected sign score is

    Σ c_j φ_j(r),   φ_j(r)=B_j(r)−B_{k−j}(r).

Here j counts **no** answers. The reflected lower half and a zero
tie complete the score. Every φ_j is nonnegative on [0,e]. Write
ℓ=Σ φ_j(e), the worst expected sign of plain majority there.
Its expectation at r=0 is one. Monotonicity in r follows by
using the same uniforms to generate the no answers at any two r.

For any antisymmetric score the expected sign at e is at most
Rℓ, so E≥1−Rℓ. For a monotone score z_k=R, so E≥R−1 too.
Multiplying ordinary majority by R attains this maximum of two
bounds. Therefore, for g<ℓ the minimizing monotone multiplier
is 2/(1+ℓ) and W=(1−ℓ+2g)/(1+ℓ). With the stronger restriction
that every (1+z_i)/2 lie in [0,1] we have R≤1. Then W≥1−R(ℓ−g),
minimized at R=1. Ordinary majority attains this among all
scores satisfying that restriction, even allowing reversals in
ordering. If g≥ℓ a constant zero sign score minimizes W instead,
with a possible tie at equality. All designs checked here have
g<ℓ. We do not optimize the tail bound over other statistics.

## Explicit lower certificates

Pick points r_i in [0,e] and signed numbers y_i with

    Σ |y_i| ≤ 1,      Σ_j |Σ_i y_i φ_j(r_i)| ≤ g.

Then every W is at least Σ y_i. Indeed, expand the sum as
Σ_i y_i(1−Σ_j c_j φ_j(r_i)) plus Σ_j c_j Σ_i y_i φ_j(r_i).
The first term is at most E, the second at most gR. A lower
certificate may use a finite grid regardless of where the
largest error occurs.

At g=0 choose d+1 distinct positive x_i=1−2r_i and use weights
proportional to

    1 / ( x_i ∏_{l≠i} (x_i²−x_l²) ).

Normalize to absolute mass one, choosing the sign giving positive
sum. These annihilate x, x³, …, x^(2d−1), by comparing the
leading coefficient of degree-d Lagrange interpolation in x²
for polynomials of degree at most d−1. Every φ_j is an odd
polynomial in x in this span. At a positive weight place mass
|y_i| on u=1−r_i for law one and u=r_i for law two. Reverse at
a negative weight. The resulting histograms agree exactly by
antisymmetry. The difference in affected fractions is Σ y_i.
The checker explicitly compares all k+1 count probabilities.

## Bounds between grid points

The numerical search only proposes scores and active points.
Inputs in the two JSON files are integers. Each base row gives
e in tenths, paid answers (zero for population), k, grid size,
the d free c_j in order, and pairs of grid index and signed weight.
Both scores and weights are in units of 10⁻¹². The grid for r
has 4,096 equal intervals. With g>0 rescale the proposed weights
by the smallest factor ≥1 satisfying both inequalities, using
a lower bound on g from integer square roots. The upper check uses
a separate upper bound. These differ by at most 10⁻¹².

For an upper certificate subtract one from each affected sign
score, giving the Bernstein coefficients of its error as a function
of the vote probability. On any subinterval the polynomial stays
between its smallest and largest local coefficients, because
Bernstein weights are nonnegative and sum to one. To cut at t,
replace each pair of neighbors a,b by (1−t)a+tb repeatedly.
The first coefficient at each stage forms the left list. The last
coefficients in reverse order form the right list. This follows
by expanding the polynomial at tv and t+(1−t)v and grouping
powers in the Bernstein basis of v. Recursive bisection proves
the stated rational bounds over both full intervals by reflection.
Lower bounds on the maximum error of a **fixed** score may use
the actual values at subdivision endpoints.

## Shared answers

A location may now have probability ρ of a single common answer
instead of independent answers. Keep independent draws with fresh
randomness and marginal error r within the same interval. The
affected expectation becomes

    (1−ρ) Σ c_j φ_j(r) + ρ c_0 (1−2r).

Absolute error is convex in ρ, so it suffices to check 0 and
the specified cap. For the upper polynomial the shared component
has degree-k coefficients that linearly interpolate the two
unanimous scores. For the dual replace φ by the corresponding
mixture vector and index the grid twice for the two endpoints.
Each shared file row is the cap in percent and a base row. A
second grid starts at index 4,097. The same monotone proof uses
the smaller of the two majority endpoint expectations, at r=e.

Copying a common answer is one stress model. Reusing the same
random answer on later draws, systematic shifts across a session,
or a class with u near one half invalidate these guarantees.
All voting laws are hypothetical.
