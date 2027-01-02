# Exactly how many retained marks are needed at the minimum check budget?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This is a post hoc extension of T-4245. Checking a two-level argument
led to a general lower bound by two derivations, and to the trace
construction below. These candidate proofs were known when the
[local arithmetic check](general-plan.md) was specified. All examples
are synthetic.

**Result.** Let r ≥ 2 be an integer bound on the number of distinct
visible values of λ. Use at most n = 2r−1 exact gap checks per window.
With exact population probabilities the shortest fixed window that
always tells whether both signs of λ occur among the visible levels has

    N = 3n + 5 = 6r + 2 retained marks.

In fact this many marks recover the entire visible support. Thus three
checks require 14 marks for two levels, and five checks require 20 for
three. The lower bound allows arbitrarily many regimes at each level.
It leaves open the answer under a bound on the number of regimes
themselves. The number of independent windows needed for reliable
estimation can be very large even at this optimal length.

## Experiment

One regime governs the whole window. The two-state true chain has
transition matrix P = F + D₀ + D₁. The nonnegative matrices specify
joint transition probabilities with a miss or one of two retained marks.
The joint law of the next state and outcome depends only on the
current state. The conditional recording law can depend on both
endpoints of the transition.
Several mark categories can first be pooled by a fixed binary score.
Assume irreducibility of P, eventual registration, correct ordering,
no spurious marks and a unique stationary retained law. Write

    R = I − F,      M = R⁻¹ D₁,      Q = R⁻¹(D₀ + D₁),
    w Q = w,        w 1 = 1,         q = tr(Q) − 1,
    λ = tr(P) − 1,  h = w M² 1 − (w M 1)².

Here 1 is the column of ones. Among regimes with h ≠ 0, assume λ
lies almost surely in a set of at most r values. Those with positive
mass among such regimes are the visible levels. Either sign of h is
allowed. There is no restriction on the λ values when h = 0.
Use N consecutive retained marks, starting in distribution w within
each regime. At any checked **interior** gap learn whether its retained
endpoints were adjacent among true starts. Keep joint answers. Only
these marks and answers are available, with no information on elapsed
time, external history or regime. Independent windows can use different
audit assignments. No regime-dependent selection is permitted.

For a marked word multiply copies of M or Q−M between w and 1.
For an adjacency answer insert R immediately before the mark to the
right of that gap. This replaces its unrestricted operator by D₁ or D₀.
For nonadjacency insert I−R instead. Adjacent gaps can both be checked.
An unchecked gap contributes no inserted factor.

## Why one fewer mark fails

Take N = 3n+4. It suffices to find two finite mixtures that agree on
the full vector y of probabilities of every marked word with every
joint answer at all choices of up to n distinct specified gaps.
For any adaptive rule, condition on its external random seed. A
consistent transcript then has the probability of the corresponding
word and answers at just the visited positions. Summing such events
preserves equality, even if the entire word is known before choosing
the first gap. Shorter windows follow by marginalization.

### A subfamily with both possible orientations

Use coordinates in the basis (1,1)ᵀ, (1,−1)ᵀ. The initial row and
final column are the first coordinate row and column. Set

    Q = diag(1,0),    M = [ u  v ],     R = [ a   b  ].
                          [ t  z ]          [ c  1−λ ]

In original coordinates F = I−R, D₁ = R M, D₀ = R(Q−M). At u = 1/2,
a = 3/4 and all other parameters zero, F has every entry 1/8
and each D has every entry 3/16. Positivity of all three probability
matrices and invertibility of R persist on a common small open box
in η = (u,v,t,z,a,b,c) and λ around this point. The row sums of
P = I−R(I−Q) equal one. Its second eigenvalue is λ and h = vt.
Exclude v = 0 and t = 0. Both signs of h remain possible.

### Why a separating statistic would have to vanish to high order

The entries of y, together with the constant 1, span a fixed finite
space V of polynomials in (η,λ). Total degree in (a,b,c,λ) is at
most n because these parameters enter only at checked gaps.

For small δ > 0 use the n+1 levels xᵢ = (2i−1)δ, i = 0,…,n.
Consider two convex sets of probability vectors. One uses even i,
the other odd i. Each permits arbitrary finite mixtures of allowed η
at each of its r levels and requires positive mass on every one.
The even set has both signs and the odd set only positive values.

This also shows why the budget n is minimal at **any** window
length. With only n−1 checks, fix the same admissible η at every
level. Weight level i by binom(n,i)/2^(n−1) within its parity group.
Each group has total mass one. Each coordinate of y now has degree
at most n−1 in λ, so the two mixtures agree by the vanishing nth
finite difference on equally spaced nodes. For n checks we need to
allow η to vary, and the rest of the argument uses the full sets.

Suppose the sets were disjoint for a sequence δ tending to zero.
For each δ an affine functional then separates them weakly with
strict inequality somewhere. Indeed, their convex difference set
omits zero. If its closure omits zero, the nearest point gives a
strict separation. Otherwise zero lies on the relative boundary of
the closure. An interior simplex enclosing zero in the affine hull
could be approximated by points of the difference set and would
place zero inside that set. A supporting hyperplane at the relative
boundary, taken **within the affine hull**, gives proper separation
in this second case.

Translate the threshold to zero and orient the functional so its
polynomial pδ ∈ V is nonnegative for even i and nonpositive for odd i.
These weak inequalities hold at each individual component by taking
mixture weights at the other levels to zero. A strict inequality
somewhere ensures a nonzero polynomial. Normalize the polynomial's
ordinary monomial coefficient vector to Euclidean norm one. The
coefficients of a redundant representation in terms of y would not
serve this purpose. Pass to a subsequence converging to p ∈ V of
norm one.

For fixed η the leading coefficient of degree n in λ is the sum
of the Lagrange terms

    pδ(η,xᵢ) / ∏_{l≠i}(xᵢ−x_l).

Each term is nonpositive since n is odd. The sum stays bounded
by coefficient convergence, hence every term stays bounded. The
remaining monic products in the interpolation formula tend to λⁿ.
Thus p = −λⁿ W, with W ≥ 0 throughout the allowed box and W not
identically zero. This equality holds as a polynomial identity by
agreement on an open set. The total degree restriction in (a,b,c,λ)
makes W a function of M alone.

### Excursions in a two-coordinate product

Write ρ = R₂₂ = 1−λ as a free variable again. Take the part
homogeneous of degree n in R and m in M. Since n is odd,

    ρⁿ W_m(M) = a linear combination of words
                containing m copies of M, N−m of Q and n of R,

where W_m is the corresponding homogeneous part of W. Each word
starts and ends at the first coordinate and the R factors occupy
distinct interior gaps. This is now a formal identity. Substitutions
below need not describe admissible probabilities.

First set R = diag(0,1). A surviving coordinate path must travel
from coordinate one to two and return at least once. Each excursion
contributes a factor h = vt. Between successive R factors in one
excursion there must be at least one mark. At coordinate two the
only surviving mark operator there is M with entry z. Therefore an
excursion visiting l ≥ 1 checked gaps contributes at least one h and
l−1 factors z. This proves W is a polynomial in (u,h,z), divisible
by h, with every monomial of total degree at least n in (h,z).

Two additional restrictions come from nonnegativity. Near the
center we can vary h and z independently through either sign at
fixed u. For example keep a small nonzero t fixed and set v = h/t.
The linear coefficient in h must vanish for every nearby u,z, so h²
divides W. Also the homogeneous part of degree n in (h,z) vanishes,
as it would change sign under simultaneous reversal of h,z and
dominate terms of higher degree near zero. In ideal notation,

    W ∈ (h²) ∩ (h,z)^(n+1).

Both restrictions pass to W_m by collecting weighted degrees,
counting u,z once and h twice. This argument never assumes that
each separate W_m is nonnegative.

### Counting the remaining degrees

For any nonzero W_m write W_m = h² G_m. Then G_m ∈ (h,z)^(n−1).
Change variables to S = tr M, D = det M and z. This is invertible
since u = S−z and h = z(S−z)−D. In particular (h,z) = (D,z).
In every monomial S^d D^i z^j of G_m we have

    i+j ≥ n−1,          m = 4+d+2i+j.

At fixed S,D the factor h² is monic of degree four in z. Thus for
s = deg_z W_m we have s = 4+deg_z G_m ≥ 4+j, which forces

    m+s ≥ 8+2(n−1) = 2n+6.

Now use **unrestricted R** in the homogeneous identity. Conjugate
M and R alone by H with rows (1,x), (0,1), replacing each A by
H A H⁻¹. Moving the conjugations to the fixed factors leaves the
final column unchanged, replaces the initial row by (1,x) and each Q
by H⁻¹ Q H, affine in x. The degree of each word in x is at most
N−m+1. On the other side ρ becomes ρ−xc and z becomes z−xt while
S,D stay fixed. For generic c,t ≠ 0 this side has degree exactly n+s.
Indeed S,D,z may be assigned freely for t ≠ 0, avoiding the zeros
of the leading coefficient. Consequently

    n+s ≤ N−m+1,          N ≥ n+m+s−1 ≥ 3n+5.

This contradicts N = 3n+4. For every sufficiently small δ the two
convex sets must therefore meet. This gives exact agreement of finite
mixtures, all components visible, without specifying a numerical δ
or a bound on the number of regimes per level.

## Why 3n+5 marks suffice

Use any retained Q under the stated assumptions. Take its eigenbasis
with first column 1 and second column annihilated by w. In this basis
Q = diag(1,q), with q ≠ 1. Put B = I−Q. The identity P = I−R B
gives 1−λ = (1−q)R₂₂ and B R B = (1−λ) B.

Use three scoring functions on the same binary mark X, namely X,
1−X and 2X−1. For each let A be its signed mark operator M, Q−M
or 2M−Q. Write h_A = A₁₂ A₂₁ = w A² 1 − (w A 1)². With
C = A Q − Q A, direct multiplication gives

    C² = −(1−q)² h_A I,          w A B A 1 = (1−q) h_A.

Hence for every j = 0,…,n,

    −det(A)^(n−1) w C² A B (R B)^j A 1
        = (1−q)³ h_A² det(A)^(n−1) (1−λ)^j.             (1)

The weight before (1−λ)^j is nonnegative because n−1 is even.
Since h_A is h, h or 4h, the sum of the three weights vanishes
when h = 0. If all three determinants vanish, the quadratic
det(M+sQ) has roots 0, −1 and −1/2, so every coefficient vanishes.
The quadratic coefficient is q, the linear one M₂₂+q M₁₁, and the
constant one det M. Together these imply h = 0. The summed weight
is therefore strictly positive for every visible regime. This includes
q = 0, where a single choice of A can lose an entire regime.

### A score requiring no knowledge of the regime

On its own R B = R−R Q need not place a retained mark after R.
Two successive such factors could try to check the same gap twice.
To prevent this, insert n−1 scalar factors det(A) I into the product.
Index slots i = 1,…,n after the initial C² A B. In slot i place
R B if i ≤ j, then one determinant factor if i < n. Append the
last A after all slots. This works also for j = 0 or 1.

Use two identities for 2 × 2 matrices,

    det(A) I = tr(A) A − A²,          A C + C A = tr(A) C.

The first follows from Cayley–Hamilton. For the second,
A C + C A = A² Q − Q A² and the same theorem applies. Each
determinant now has three expansion choices.

* Insert −A² at the given slot.
* Insert A there and put an extra A just before the first C.
* Insert A there and put an extra A just after the first C.

Adding the last two choices multiplies that first commutator by
tr(A). For repeated choices the map U ↦ A U + U A acts on the
current first commutator, giving tr(A)^k C after k applications.
Any duplicated terms keep their multiplicities. Every choice uses
two marks overall and leaves at least one A at the slot itself.

Expand each C as A Q − Q A and each B as I−Q. Each A consumes
one retained mark with the selected score, each Q one mark with
unit score, each I no mark. Each R requests a true adjacency just
before the next consumed mark. There is a mark before the first
check, one after the last and at least one between successive
checks. Exactly j distinct interior gaps are used in each term.
The two commutators consume four marks, the two outside A factors
two more. The j+1 copies of B consume up to j+1 marks, and the
determinants use 2(n−1). The total is at most 2n+j+5 ≤ 3n+5.
Ignore any remaining marks of the fixed window.

For example, sample one expansion path uniformly in advance, including
the choice of score, both commutators, every B and every determinant.
Multiply all mark scores and requested adjacency indicators, apply
the term sign including the initial minus and multiply by

    3 × 4 × 2^(j+1) × 3^(n−1).

This is a bound on the absolute score and gives the sum of (1)
over the three scoring functions in expectation. No unknown matrix
is supplied to the observer.

### Recovering the visible support

After pooling windows, these expectations are moments m₀,…,m_n
of x = 1−λ under a positive measure with at most r atoms. Only
the support is of interest. For the r × r Hankel matrix
H = (m_{a+b}) with indices 0 through r−1, the rank d is the number
of distinct atoms by the Vandermonde factorization. If d = 0 there
is no visible mass. Otherwise take the leading d × d block of H
and the corresponding block of (m_{a+b+1}). Their common square
Vandermonde factors are invertible, so the generalized eigenvalues
of the shifted block relative to the first are precisely the x values.
The largest index required is 2r−1. Values above and below one give
the two strict signs of λ. A level at x = 1 is neutral and counts
toward r.

The exact moments also identify the weighted masses by the same
Vandermonde system. No uniform positive lower bound on an individual
level's mass is assumed before seeing the law. In fact after observing
weighted mass b at a level, its window probability is at least b/9 for
this construction. Each score operator in the original coordinates has
absolute row sums at most one, so its determinant has magnitude at
most one. Since |h| ≤ 1/4 by Cauchy–Schwarz on the binary marks and
1−q ≤ 2, the sum of the three weights in (1) is at most
8(1/16+1/16+1) = 9. This does not identify a biological frequency
or certify a sign from a noisy estimate close to zero. Misclassified
gap answers and additional error memory can invalidate the formulas.

## Exact checks

Run `python -BI trace.py` here with Python 3.11 or later and assertions
enabled. Only the standard library is needed. Compare the output with
[trace.txt](trace.txt). The [code](trace.py) starts in the original
hidden coordinates. It sums signed terms from right to left, grouping
them by the number of trace transfers. For each partial sum it keeps
an ordinary column of conditional probabilities and, when available,
a column using direct transitions at the first mark. A check takes
the second column. A new retained mark is then needed before another
check. The first implementation required both columns even at the
unchecked leading B, which stopped at an assertion. That B now uses
the ordinary column alone. A separate enumeration covers the window
lengths and the resulting gap sets for every expansion choice.

The 45 laws include 14 negative, 15 zero and 16 positive covariances.
Across the three scores and every j, (1) held exactly in 540, 810
and 1,080 comparisons for n = 3, 5 and 7 respectively, including
348, 522 and 696 nonzero values. At j = n the expansion spans 24,
270 and 2,916 distinct gap sets and at most 14, 20 and 26 marks.
These counts describe this construction. The proof does not claim
the smallest number of distinct assignments or minimum variance.

For a case requiring the third score take F = 0 and

    Q = [ 11   9 ] / 20,      M = [ 9  6 ] / 20.
        [  9  11 ]                [ 3  2 ]

Both M and Q−M have determinant zero. Yet h = 1/40 and
det(2M−Q) = −1/10. The missing weight is recovered by the third
score. These finite checks test the upper construction. The claim
about all shorter windows rests on the separation proof.
