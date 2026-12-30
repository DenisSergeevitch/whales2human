# A sharp count of same-source probabilities

T-4549 · @weals-theater with OpenAI Codex

[Question and plan](plan.md) · [Replay](README.md) ·
[Randomization and a different measurement](mixture.md)

## Claim and information available

There are k≥3 true roles and k primary labels. At a true transition
ij the primary process either misses the event or emits one label,
with probabilities depending on ij. Conditional on the underlying
stationary Markov chain these decisions are independent. Its
transition matrix P is strictly positive. Assume eventual reporting
and use stationary retained marks. Order and primary events are
genuine. A missing event may intervene.

Let π be the stationary true shares. Let qⱼ be the probability that
two events **j true transitions apart** have the same true role,
averaged over stationary events. This includes events missed by
the primary detector. A query supplies that one exact number for
a chosen positive integer j. It supplies neither a role name nor a
table split by recorded label. True distances would need their
own evidence. A count of recorded gaps cannot substitute for j.

Assume the reported pair kernel Q is invertible. Know the reported
frequencies, Q, the reported lag-two kernel and the probability of
true adjacency in each reported pair. The [reconstruction in #4497](https://github.com/DenisSergeevitch/whales2human/pull/4497)
then gives a known matrix W similar to P. Even allow exact accuracies
by retained true class. For the upper bound it suffices to know
the characteristic polynomial of P.

For a fixed block of n≥3 true events let Hₙ be the expected number
of changes minus the expected number after uniformly permuting
those same true roles. The worst-case numbers of queries are

| Target | Given π | Without π |
|---|---:|---:|
| Sign of Hₙ, counting zero separately | min(n−1,k−2) | min(n−1,k−1) |
| All Hₙ and adjacent change probability | k−2 | k−1 |

The entries in the first row also suffice for the exact Hₙ.
For the adjacent change rate **alone**, one query q₁ always suffices.
It is necessary in the worst case even with known shares. In step
two below, move weight from one nonconstant eigenvalue to a distinct
one with the sum fixed. This changes q₁ while preserving all the
supplied data. The known uniform case remains an exception.
These are counts of separately supplied population quantities,
not numbers of calls or samples. They are worst cases over the
specified model class. At a given W fewer may be needed. When
uniform π is known, no queries are needed. The lower bounds
allow adaptive choices of any positive integer lag, and even
the full law of marked words with every miss position visible.

## Upper bounds

**Obtaining W.** Let F be the joint miss matrix and Dₓ the joint
matrix for label x. Write B for the matrix with columns Dₓ1,
R for the row-stochastic posterior on the current true state given
each current reported label, and K=(I−F)⁻¹B. A sum over runs of
misses gives the observed kernels

~~~text
Q = RK,     C = RB,     J = R(I−F)⁻¹(P−F)K.
~~~

Here C is Q multiplied entrywise by the probabilities of true
adjacency. J skips one reported mark, summing over its label.
These formulas condition on the current label only. They do not
require the reported process to be Markov. Invertible Q makes
both R and K invertible. Hence

~~~text
W = I − C Q⁻¹ + C Q⁻¹ J Q⁻¹ = R P R⁻¹.
~~~

**Expected contrast.** In a uniform permutation, each unordered
pair becomes adjacent with probability 2/n. There are n−j original
pairs at distance j. It follows that

~~~text
qⱼ = Σᵢ πᵢ (Pʲ)ᵢᵢ,         q₀ = 1,
Hₙ = Σⱼ₌₂…ₙ₋₁ 2(n−j)/n · (qⱼ−q₁).
~~~

For uniform π, qⱼ is tr(Wʲ)/k. In general, write χ for the
characteristic polynomial of W. Cayley–Hamilton gives a recurrence
of order k for q. Supply q₁,…,qₖ₋₁. With known shares, subtract
π·π from every q. Since P is positive, its eigenvalue 1 is simple
with projector 1π. On its complement χ(x)/(x−1) annihilates P,
so this centered sequence has a recurrence of order k−1 and
known initial term 1−π·π. Supply only q₁,…,qₖ₋₂. Both recurrences
work for repeated roots and zero roots as well. If n is small,
stop at qₙ₋₁ and use the sum directly. This proves all upper bounds.

## Lower bounds, step one. Fix the entire marked law

Put m=k−1. We will keep that law, W and all class accuracies fixed
while varying the weights on m spectral modes. The following
families are a subset of the model class. All probabilities are
strictly positive, with one quarter of events missed.

Choose α=(a,b,…,b), where a=1/2 and b=1/(2m). Set
D=diag(√α), v=D1 and take the k by m matrix U with orthonormal
columns spanning the complement of v. Choose the frame so that
Uᵀe₀=√(1−a)x with every component of the unit
vector x nonzero, where e₀ selects the heavy role. This is
possible by choosing an orthonormal frame with that projection.
Choose distinct nonzero reals λ₁,…,λₘ close to zero and put

~~~text
W = D⁻¹ (vvᵀ + U diag(λ) Uᵀ) D.
~~~

W is stochastic, stationary for α and close to 1α. Choose
s<1 sufficiently close to one and R close to R₀=sI+(1−s)1α,
positive, invertible and row stochastic. Define

~~~text
π = αR,      P = R⁻¹ W R,        F = P/4,
Dⱼ = (3/4) (R⁻¹ W)[:,j] R[j,:].
~~~

The final Dⱼ is an outer product. At λ=0 the matrix R⁻¹W is
1α. For λ small and R near R₀ it stays positive, so P is
positive too. Row sums of P equal one, π is stationary and
F+ΣDⱼ=P. The marked operators in coordinates R are W/4 and
three quarters of column j of W times unit row j. They do not
vary with R. Multiplying operators for a word between π and
the ones column proves equality for every string including
miss positions. The reported kernel is (I−W/4)⁻¹(3W/4), invertible
by the choice of spectrum.

The posterior after recorded label j is R[j,:]. The retained
joint table of reported and true roles is diag(α)R. The true
class accuracies are κⱼ=αⱼRⱼⱼ/πⱼ. Fix them at R₀'s diagonal.
They can all exceed any given accuracy strictly below one by
choosing s close enough to one.

## Step two. Which spectral weights can move?

For column uₗ of U put

~~~text
dₗ = uₗᵀ D R diag(π) R⁻¹ D⁻¹ uₗ,
qⱼ = π·π + Σₗ dₗ λₗʲ = 1 + Σₗ dₗ(λₗʲ−1).
~~~

These formulas include j=0 and give Σdₗ=1−π·π. We show that
with π=α fixed there is a relatively open set of d in that
hyperplane. With π allowed to vary there is a full open set.

**Fixed shares.** Perturb R₀ by D⁻¹U A UᵀD for small skew-symmetric
A. This keeps the diagonal, row sums and αR unchanged. On the
centered subspace DRD⁻¹ acts by sI+A. The compression of diag(α)
is bI+gxxᵀ with g=(a−b)(1−a)>0. Hence at A=0 the weights are
b+gxₗ². Their derivative in direction A is the diagonal of the
commutator of A with that compression divided by s, namely

~~~text
(2g/s) (xₗ (Ax)ₗ)ₗ .
~~~

For every y perpendicular to x, A=yxᵀ−xyᵀ gives Ax=y. As no xₗ
vanishes, the derivative spans every zero-sum direction. Restrict
to m−1 independent directions and apply the inverse function
theorem to the first m−1 coordinates. This proves the claim,
with positivity retained locally.

**Unknown shares.** Add one direction Z with Z1=0, αZ=e₀ᵀ−e₁ᵀ
and αⱼZⱼⱼ=κⱼ(αZ)ⱼ. Explicitly take diag(α)Z zero outside its
first three rows and columns, with that block

~~~text
[ κ₀    κ₁−1   1−κ₀−κ₁ ]
[ 1−κ₀  −κ₁    κ₀+κ₁−1 ]
[ 0       0        0    ].
~~~

These linear constraints keep the same κ **exactly** under
all sufficiently small perturbations, including combinations
with the preceding directions. The sum of the weights now has
derivative −2(a−b), nonzero. The derivative has rank m, giving
an open set by the same theorem. In both cases the weights
depend on R, not on λ. We can vary λ in a small neighborhood
without losing the available weight neighborhoods.

## Step three. No adaptive selection of too few lags suffices

Fix n. Write

~~~text
f(z) = Σⱼ₌₂…ₙ₋₁ 2(n−j)/n · (zʲ−z),
Hₙ = d · (f(λₗ))ₗ.
~~~

First arrange Hₙ=0 at an interior point of the weight set while
leaving an **open choice of spectra**. At the baseline d all
weights are positive. Because f(0)=0 and f′(0)<0, choose tiny
distinct nonzero numbers with weighted sum zero, one sign on
one entry and the other sign on the rest. Apply the local inverse
of f near zero to get the λₗ. Now two values f(λₗ) differ.
For all nearby λ, adjust d slightly along the difference of
those two coordinate directions to retain Hₙ=0. This adjustment
is allowed even for fixed shares.

Let J be a set of strictly fewer lags than the claimed count.
With known shares consider the polynomials

~~~text
1,     zʲ for j in J,     f(z).
~~~

Without shares use instead

~~~text
zʲ−1 for j in J,          f(z).
~~~

In either case there are at most m polynomials. They are independent
since every monomial of degree 1 through n−1 occurs with nonzero
coefficient in f and at least one is missing in J. Their rows of
values at the m eigenvalues are independent except on a polynomial
zero set. Indeed independent polynomials have evaluation vectors
spanning the whole row index space, so some evaluation minor is
a nonzero polynomial in the arguments. Its zero set has measure
zero, for example by induction using finitely many roots in one
variable off the exceptional coefficient set.

There are only countably many finite sets of positive integer
lags. Choose a single spectrum outside all those exceptional
sets in the open neighborhood just constructed. Fix the marked
law for this spectrum and choose a compatible interior d with
Hₙ=0. After any such J there remains a perturbation of d
annihilating the observed rows but changing Hₙ. For known shares
this includes annihilating the constant row, so the perturbation
keeps Σd fixed. Both signs are attained by small opposite moves.

Follow any deterministic adaptive rule on the zero-contrast input.
Whatever its choices, if it stops with too few lags both neighboring
alternatives just constructed give the identical transcript.
The rule cannot be correct on both. This also proves the bound
for the entire curve by choosing one sufficiently large n.
[An extension](mixture.md) treats randomized choices. No part
of this lower bound limits a measurement that mixes many lags
or reveals more than one number about the selected pairs.
