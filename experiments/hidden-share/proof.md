# Which fraction can hide?

T-4399 · [Question and results](README.md) · [Exact witnesses](witness.py)

Consider **window frequencies**, with one draw of a regime per window.
All the equalities below concern probability laws. The number of
independent windows needed to approximate such a law is a separate issue.

## Two statements

Let k ≥ 1 and 0 < γ ≤ b < 1. In each stationary regime the second
eigenvalue λ of the true two-state transition lies in [−b,b]. A visible
regime has nonzero lag-one covariance h in its retained binary marks.
Assume some positive probability of visibility. Either

* no visible regime has λ < 0, or
* at least a fraction α of the visible mass has λ ≤ −γ.
  Any remaining visible mass may have either sign.

The null and alternative do not exhaust the possibilities. A positive
finding can reject the null without certifying the stipulated fraction.
The alternatives include a margin so that a **uniform** question makes
sense. Do not select γ using the same evidence and read off a confidence
level.

A check answers whether a specified interior gap hides **zero** real
starts. No other information arrives with that answer. We can choose
up to k different gaps given the marks and earlier answers. Different
windows may use different designs. Knowing the experiment means knowing
the distribution for every such design.

Write H for the least odd integer ≥ k and set

    L = 2H + k + 5
    Z = [1 + T_k(1 + 2γ/b)] / 2
    c = 1/Z,

with T_k(cos θ) = cos(kθ). The following conclusions hold without a
bound on the number of regimes or distinct eigenvalues.

| Meaning of mass | When is separation guaranteed? |
|---|---|
| Probability weighted by W below | Exactly α > c with L marks. At α ≤ c even all lengths can agree. |
| Ordinary probability, conditional on visibility | Exactly α > c for the family of laws at all lengths. For any one fixed length, every α < 1 can hide, even checking all gaps. At α = 1 a single check with eight marks suffices. |
| Ordinary, with U ≥ d > 0 on visible regimes | At α > c a finite length given below suffices. No lower bound on the overall probability of visibility is needed for this population statement. |

Apart from the [one-check endpoint](endpoint.md), no optimal length claim. The first and third rows do **not** make W
or U observable in a single window.

## Turning adjacency questions into moments

Use row probabilities. Let nonnegative F, D0, D1 give the transition
together with a missed start, a retained zero or a retained one. P is
their stochastic sum. Assume eventual retention from both states and
irreducible Q below. Start in its stationary w. Thus a retained window
is unselected by future length or behavior. Set

    R = I − F                 Q = R⁻¹ (D0+D1)
    M = R⁻¹ D1                B = I − Q
    h = w M² 1 − (w M 1)²     w Q = w,   w 1 = 1.

A retained mark of one uses M, a zero uses Q−M. A checked gap with
answer yes inserts R immediately before the operator for its right
mark, since R M = D1 and R(Q−M) = D0. Answer no inserts F. Summing
over ignored marks uses Q. There are no inserted false events.

Here we reuse the [three-score construction of #4245](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md).
For clarity the entire scoring rule follows. Score a binary mark X by
X, 1−X or 2X−1. For each corresponding A in (M, Q−M, 2M−Q), let

    C = A Q − Q A                   h_A = w A² 1 − (w A 1)²
    W = Σ_A (1−q)³ h_A² det(A)^(H−1),

where q is the other eigenvalue of Q. In the basis with first column
1 and second column killed by w, Q = diag(1,q), h_A = A₁₂ A₂₁,
C² = −(1−q)² h_A I and w A B A 1 = (1−q) h_A. Also P = I−R B
gives B R B = (1−λ) B. Consequently

    −Σ_A det(A)^(H−1) w C² A B (R B)^j A 1 = W (1−λ)^j       (1)

for j = 0,…,k. Here det(A)^0 = 1 even if det(A) vanishes.
The weights are nonnegative because H−1 is even and q < 1.
The three h_A values are h,h,4h. Vanishing of all determinants
would make det(M+sQ) zero at s = 0,−1,−1/2. All coefficients
would vanish, forcing q = 0, M₂₂ = 0 and h = 0 in this basis.
Thus W > 0 exactly when h ≠ 0.

To implement (1), reserve H slots just after the first B. In slot i
put R B if i ≤ j, then one determinant if i < H. For each determinant
sum three terms. Insert −A² at the slot, or insert A there and put
one more A immediately before or after the first C. This uses

    det(A) I = tr(A) A − A²,      A C + C A = tr(A) C,

both from Cayley–Hamilton. Repeated left and right insertions keep
multiplicities. Expand C = A Q − Q A and B = I − Q. Each A consumes
one scored mark and Q consumes one unscored mark. I consumes none.
For R multiply by the yes indicator for the next gap. Each required
gap has marks on both sides, with a mark separating successive R's.
At most 4+2+(j+1)+2(H−1) ≤ L marks are needed. Ignore remaining
marks. The expression is a sum of expectations using **different**
designs, each asking j questions. One may randomly select one term
before observation and divide its signed score by its sampling
probability. No design needs to observe the union of all requested gaps.

## Detecting a weighted fraction

Put p(x) = [1 + T_k(1−2x/b)]/2. For x in [0,b] it lies in [0,1].
For negative x it increases as x decreases by T_k(cosh y) = cosh(ky).
In particular p ≥ Z on [−b,−γ] and p ≥ 0 everywhere in the model.
Write p(λ) in powers of 1−λ. Subtracting the order-zero score gives
the observable contrast

    E[W (p(λ)−1)].

It is nonpositive under the null and at least E[W] · (αZ−1) under
the weighted alternative. This proves sufficiency. At ordinary share
one this also works with k = 1, using H = 1 and L = 8.

## Two populations with the same evidence at equality

Here is why looking at the whole transcript cannot improve the threshold.
Work in the basis with columns (1,1) and (1,−1). Fix a = 1−b and
0 < t ≤ a/[8(1+b)]. Vary x in [−b,b] and use

    Q = diag(1,0)               M = [[1/2, t], [t, 0]]
    R = diag(a,1−x)             F = I−R
    D1 = R M                    D0 = R (Q−M).

In physical coordinates F has entries (b±x)/2. Each D entry is a/4
plus a signed combination of at and (1−x)t divided by two. Its
deviation is at most t, strictly less than a/4. The rows of P sum
to one, P has eigenvalues 1,x, and the miss probability given the
starting state is b. State transitions still depend on whether a start
was missed. Q has both rows (1/2,1/2), h = t². All regimes share
the same **positive** W at fixed t.

An exact transcript probability starts with the first coordinate
and ends at the first coordinate in this basis. Unchecked mark
operators do not depend on x, and either answer at a checked gap
is affine in x. Thus the probability is a polynomial of degree ≤ k
in x regardless of N. A fixed adaptive strategy partitions transcripts
by its realized queries. Each leaf at a given mark word still has this
form. Averaging over external randomization preserves the conclusion.

Use increasing extrema x_i = b[1−cos(iπ/k)]/2 for i = 0,…,k. Let
l_i be the coefficient at −γ of Lagrange interpolation on these nodes,

    l_i = ∏_{r≠i} (−γ−x_r)/(x_i−x_r).

The sign is (−1)^i. Interpolate the constant 1 and the polynomial p,
whose node values are one for even i and zero for odd i. We get
Σ l_i = 1 and Σ_even l_i = Z. Use the two distributions

    null         l_i / Z at even nodes
    alternative  1/Z at −γ and −l_i / Z at odd nodes.

Each sums to one and all coefficients used as probabilities are positive.
The integrals of every polynomial of degree ≤ k agree. Hence **all**
transcript laws agree, even across arbitrary finite window lengths, for
ordinary and weighted shares c. The same example covers every smaller
required share. No invisible component was used.

## Ordinary share for a fixed length

Now fix any N, allow all N−1 gap checks and vary t as well.
Write v(x,t) for the vector of full word and answer probabilities.
For each fixed answer pattern all shorter observations follow by
marginalization. Every path from coordinate one back to one uses an
even number of off-diagonal entries. Thus the coordinates are polynomials
of degrees at most N−1 in x and m = floor(N/2) in t². At t = 0
they do not depend on x at all. The limiting channel is a mathematical
device only. It will receive no mass.

Use any N distinct x_i in [0,b] and any m distinct positive admissible
t_j. Write l_i for interpolation in x at −γ, and L_j for the Lagrange
basis in t² on the nodes 0,t_1²,…,t_m². Subtract v(0,t) and interpolate
in both variables to obtain the exact vector identity

    v(−γ,t) − v(0,t) = Σ_i Σ_{j=1}^m l_i L_j(t²) [v(x_i,t_j) − v(0,t_j)].    (2)

The sum uses all x nodes and only the positive t nodes. The missing
term at zero vanishes. For N = 1 the difference is already zero.
For 0 < α < 1 multiply (2) by α. Move each term of its right side
with a negative coefficient to the left, and the subtracted αv(0,t)
to the right. The left contains α at the negative level and the right
contains no negative level. Corrective mass on each side is at most

    α Σ_{i,j} |l_i L_j(t²)|,

which tends to zero as t ↓ 0 since L_j(0) = 0. Take a strictly positive
t small enough to fit the corrections into 1−α. Fill any leftover mass
equally on the two sides at an identical visible null regime. This proves
exact agreement, including the marks and **all** adjacency answers.
The witnesses can depend on N. The claim does not say a single such
pair works for arbitrarily large N.

## From a weighted fraction back to ordinary frequency

The challenge is to adjust weights without knowing which regime produced
a window. Products of expectations from **different windows** would mix
regimes. Instead implement a scalar multiple of the identity inside
the same dependent window. Define

    U = (1−q) W,          U I = Σ_A C⁴ det(A)^(H−1).

The matrix equality follows from C² above. Each determinant can be
expanded as for (1), with its slot after the fourth C. This uses at
most J = 8+2(H−1) = 2H+6 marks and zero checks. The expression is a
matrix identity before applying w or 1. Concatenating copies therefore
multiplies by powers of U even with dependence. Each individual term
consumes the stated number of marks. A constant identity consumes none.

In (1) replace the first C by 2C−Q C−C Q. This equals (1−q) C since
Q C + C Q = tr(Q) C and tr(Q) = 1+q. It remains a scalar multiple
of C during determinant expansion. This replaces W by U at a cost of
at most one extra mark. Consequently, for any degree-r polynomial g
with g(0) = 0 and degree-k polynomial f (or lower degrees), we obtain

    E[g(U) f(λ)] with ≤ k checks and ≤ L+1+(r−1)J marks.       (3)

Use g(U)/U as a polynomial of degree ≤ r−1, without dividing a noisy
estimate by an estimated weight. Expand (3) linearly, paying only
the largest term's length. Each term is scored on its own prefix.

We have 0 ≤ U ≤ 18. Indeed |q| ≤ 1 and |det A| ≤ 1 since the absolute
row sums are at most one. By Cauchy–Schwarz, |h| ≤ 1/4, so
Σ_A h_A² = 18h² ≤ 18/16. Visibility is exactly U > 0.

* With all lengths available take g_r(u) = 1−(1−u/18)^r. These functions
  increase to the visibility indicator and are bounded by one. Use
  f = p−1, bounded on [−b,b]. Dominated convergence gives the ordinary
  contrast times the probability of visibility. Its sign separates
  the two populations for α > c. This statement concerns exact laws,
  with the **same distribution of regimes at every length**.
* With visible U ≥ d, 0 < d < 18, set z = (18+d)/(18−d), K = T_r(z)
  and

      g(u) = [K − T_r((18+d−2u)/(18−d))] / (K+1).

  It vanishes at zero and lies in [(K−1)/(K+1),1] on [d,18].
  Use (3) with f = p−1. Under the null the expectation is nonpositive.
  Under the ordinary alternative it is at least the probability of
  visibility times

      α Z (K−1)/(K+1) − 1.

  Choose the first positive integer r for which this is strictly
  positive. It exists for α > c by the hyperbolic cosine formula.
  If d = 18 take g(u) = u/18 directly. This proves a finite design,
  with no assertion that its variance is small or that it is shortest.

These arguments do not require aperiodicity, independent gaps or a
limit of conditional distributions along a single hidden trajectory.
The scalar in (3) is a signed sum of **observable** products. None
of the matrix entries of a regime needs to be supplied at scoring time.

## Related ideas

[Wu and Yang](https://arxiv.org/abs/1504.01227) use polynomial
approximation and matching moments for unseen symbols.
[Bertsimas and Popescu](https://epubs.siam.org/doi/10.1137/S1052623401399903)
study probability bounds from moments. See also
[heterogeneous detection in repeated counts](https://museucienciesjournals.cat/en/abc/issue/27-1-2004-abc/individual-heterogeneity-and-identifiability-in-capture-recapture-models.pdf).
Here a moment bound alone would leave open whether the marks or adaptive
gap answers carry more information. The stochastic construction and
the within-window scalar identity address that extra question.
