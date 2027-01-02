# Why two histogram laws can recover chronological word probabilities

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study and checks](README.md) · [Initial plan](plan.md) · [Extension](whole-plan.md) ·
[Sources and credit](../../SOURCES.md#s4092m-counts-and-order)

## What is identified

Take the **population distribution of the histogram** in a complete
batch of n consecutive retained events and separately that for m > n.
Assume n is even and at least two. The stationary model below has two
hidden roles and any finite mark alphabet. Errors can depend on both
roles of a transition.

* These two distributions determine the probability of every
  chronological **retained mark word**, up to reversing **all** words
  together. With two mark types the reversal has no effect.
* Unless the marks are independent and identically distributed (iid),
  they also determine the retained second eigenvalue κ, including its
  sign. A single prespecified contrast suffices if its lag-one covariance
  is nonzero.
* The order of an individual batch, the latent assignments and the
  mechanism of missing events can all remain unknown.

Stationarity refers to the original retained sequence. External batch
identifiers must cover all and only the retained events in an unselected
block at a stationary index. Selecting batches for quick completion or
choosing the start at a change of role can violate this condition.
Permutations **inside** a batch may use any information. The two
distributions need no joint pairing. Independence of repetitions is an
additional requirement of the [sample test](limits.md).

Related results address [ordered observations](https://arxiv.org/abs/1306.4657)
and [membership in a binary hidden Markov model](https://arxiv.org/abs/1206.0500).
Here the input consists of unordered batches and reporting can depend
on the full transition. We make no priority claim.

## Which sign transfers

Let the true irreducible transition matrix P have off-diagonal entries
a,b. Then λ = 1−a−b. Under stationarity the true switching probability
is 2π₁π₂(1−λ), where π is its stationary row. Thus λ < 0 means more
switches than independent roles at the same proportions.

Conditional on the true path, generate reports independently by step.
Let F and D_x include transition probabilities for a miss and a report
of mark x, respectively. They sum to P. Require eventual detection,
one report per retained event and no extras. As in
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031),
the geometric sum over misses gives

    M_x = (I−F)⁻¹ D_x,     Q = Σ_x M_x,     w Q = w.
    Pr(x₁ … x_j) = w M_{x₁} … M_{x_j} 1.

Assume Q irreducible. Its second eigenvalue κ is in [−1,1). Under
complete detection κ = λ. If the probability of detection depends
only on the new role and both probabilities are positive, write R
for their diagonal matrix. Then

    Q = (I−P(I−R))⁻¹ P R,
    κ = det Q = λ det R / det(I−P(I−R)).

The denominator is positive since the spectral radius of P(I−R) is
less than one. This proves transfer of sign even with errors depending
on both roles **after** detection.

For unrestricted losses, adapt a counterexample from
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
For i,j in {−1,+1} let F(i,j) = 1/4 + (1−z)ij/2 and
D(i,j) = 1/4 − zij/8. A detection prints j exactly. Both z = 3/5
and z = 11/10 are valid. In the constant and sign directions F has
eigenvalues 1/2,1−z and D has 1/2,−z/4. Hence Q has eigenvalues
1,−1/4 and the same eigenvectors in both cases. Each M_x just keeps
column x of Q. **All ordered words agree** while λ equals 1/4 versus
−3/8. No histogram can repair this ambiguity.

## Recovering κ

Choose a basis with first column 1 and second column centred under w.
Then Q is diagonal with entries 1,κ and both boundary vectors in a
word probability select the first coordinate. Write

    A_x = [ μ_x   u_x ]      Σ μ_x = 1,     Σ u_x = Σ v_x = 0,
          [ v_x   d_x ]      Σ d_x = κ.

Here A_x represents M_x in that basis. μ is the mark distribution,
known from expected counts divided by batch size. For real mark scores
f let μ(f) = Σ μ_x f_x. Define

    H(f) = Σ (f_x − μ(f)) A_x = [ 0     u(f) ],
                                 [ v(f)  h(f) ]
    g(f) = u(f)v(f),             h(f) = d(f) − κ μ(f).

Let B_j(f,t) = E ∏_{i=1}^j [1+t(f(X_i)−μ(f))]. This polynomial uses
only the histogram. Matrix multiplication makes it the top-left entry
of (Q+tH)^j in the chosen basis. Its quadratic and cubic coefficients are

    [t²] B_j = g(f) L_j(κ),      L_j(k) = Σ_{r=1}^{j−1} (j−r) k^(r−1),
    [t³] B_j = g(f) h(f) L'_j(κ).

For a pair r apart, the two selected factors contribute g κ^(r−1).
For a triple with outer distance r, the middle factor must stay in
the second coordinate. Its r−1 possible positions give the derivative.
In particular g is the chronological lag-one covariance. The quadratic
coefficient D(j) equals half the excess variance of the score sum
over j independent marks. This uses the ordinary stationary sum
identity behind [Markov binomial counts](https://doi.org/10.3150/09-BEJ194).

For a nonzero quadratic coefficient take the ratio D(m)/D(n).
It equals L_m/L_n. **This function is strictly increasing on [−1,1)**
for every even n and m > n.

* For k ≥ 0 compare polynomial coefficients. The ratios
  (m−r)/(n−r) increase with r for r < n and the numerator also has
  higher positive powers. Grouping terms of the derivative numerator
  by distinct degrees s > t gives positive multiples of
  (s−t)k^(s+t−1). At zero the derivative is positive.
* For k = −x, 0 < x < 1, put
  B_j = [j(1+x)−1+(−x)^j]/j. Then L_j = j B_j/(1+x)² > 0.
  The desired derivative sign is equivalent to
  B_m/B'_m > B_n/B'_n, with primes here denoting derivatives in x.
  For even j, B_j increases with j because (1−x^j)/j decreases
  (average of a decreasing geometric sequence times 1−x).
  Also B'_j = 1+x^(j−1) decreases. For odd m,
  B_m/B'_m ≥ 1+x−1/m, since B'_m = 1−x^(m−1) and
  1+x−1/m ≥ x/m. For even n, B_n/B'_n ≤ 1+x−1/n by
  the same inequality. Continuity covers −1.

Thus the ratio must lie between floor(m/2)/(n/2) inclusive and
m(m−1)/[n(n−1)] exclusive. Its value at zero is (m−1)/(n−1).
The sign rule can avoid division. Multiply D(n) by
(n−1)D(m)−(m−1)D(n) and take the sign of the product.
If D(n) is zero the chosen contrast gives no answer.

For n = 2 and m = 4, κ = √(D(4)/D(2)−2)−1. Length three supplies an
extra check D(2)[D(4)−2D(2)] = [D(3)−D(2)]² with D(3)/D(2) in
[1,3) for nonzero D(2). If D(2) = 0 the other two must vanish as
well. An exact failure excludes the joint assumptions. Sampling error
needs separate treatment.

### If the shorter length is odd

For k = −x with 0 < x < 1, multiply
(n−1)L_m − (m−1)L_n by (1+x)². With both lengths odd this gives

    −x [(m−n) − (m−1)x^(n−1) + (n−1)x^(m−1)].

The bracket decreases to zero at x = 1. Thus negative k gives a
ratio below the zero benchmark except that −1 and 0 coincide.
With n odd and m even the last term in brackets changes sign.
Near −1 the ratio then exceeds the benchmark. Positive k near
zero and negative k can agree by continuity. In particular for
n = 3, m = 6 the ratio at −1 is 3, also attained at the positive
root of (1+k+k²)² = 2+k. Use a sufficiently small common negative
D(3), scaling g = D(3)/L_3(k) in each model. At −1 print the current
role with an independent sign flip of suitable probability. For the
positive root take u = −v = √(−g), h = 0 in the construction below.
This collision concerns second moments only.

## Recovering the full mark law

If g vanishes as a polynomial, one entire linear form u or v is zero.
All A_x are then triangular in the same direction. The top-left entry
of each product is the product of the μ_x, so the marks are iid.
Conversely an iid law supplies no κ information here, as it can be
printed independently of any chain. Zero D(n) for a single contrast
is insufficient to infer this case. Testing g on coordinate vectors
and their pairwise sums suffices at the population level.

Otherwise g is known as a polynomial. For −1 < κ < 1, L'_m is
positive for m ≥ 3. At k ≥ 0 this follows from its coefficients.
At −x its numerator after multiplication by (1+x)³ is

    (m−2)+mx + m(−x)^(m−1) − (m−2)(−x)^m.

For even m this is (m−2)(1−x^m)+mx(1−x^(m−2)) and for odd m
all terms are positive. Recover h by polynomial division of the
cubic coefficient by g L'_m(κ). At κ = −1 the original Q forces
alternation. Every M_x has zero trace, so d_x = −μ_x and h = 0,
even when the derivative vanishes.

Factor g over the reals as u v. Uniqueness of polynomial factorization
leaves reciprocal rescaling and exchange of the two linear forms.
Rescaling is a diagonal change of basis preserving every word
probability. Exchanging u and v transposes **every** A_x. It reverses
all words together. The reverse is attainable since its original
nonnegative operators are diag(w)⁻¹ M_xᵀ diag(w) and one can use
complete detection. This is a statement about probabilities.
It does not undo a physical permutation.

With two mark types, u and v each sum to zero and so are proportional.
The transposition then amounts to a rescaling. With more mark types
a single oriented pair probability with u_x v_y ≠ u_y v_x would
resolve the ambiguity. If all these products agree, u and v are
proportional and every word is already reversible.

## Checking existence

The identities above alone do not ensure nonnegative probabilities.
For exact input first check both tables, common marginals, quadratic
and cubic identities, and real factorization with the stated sums.
In the iid case check both multinomial tables directly. Otherwise
recompute both entire count tables from the candidate operators,
including coefficients above degree three.

One further necessary and sufficient test for the unrestricted retained
model asks for two real numbers a < 0 < b. At **each** x in {a,b} and
for **each** mark y require

    p = μ_y + x v_y ≥ 0,       a p ≤ u_y + x d_y ≤ b p.

Indeed the two rows of the basis matrix are (1,a),(1,b) up to
relabeling. Their stationary average is (1,0). The inequalities
express each row times A_y as a nonnegative combination of these
rows, even when p = 0. Returning to that basis gives nonnegative
joint matrices summing to a stochastic matrix with positive
stationary probabilities and second eigenvalue κ < 1, hence
irreducible. This constructs a complete-detection witness. Necessity
follows by reversing this reasoning, allowing for rescaling and time
reversal. Extra restrictions on the observation law would need new
checks.

These are finite polynomial conditions. For example, split b > 0
into intervals and singleton points using the inequalities in b alone.
After fixing such a piece, the mixed conditions are linear in b for
each a. Split a < 0 at zeros of their coefficients, keeping equality
cases. Compare every resulting lower bound with every upper bound,
respecting strict endpoints. Clearing denominators of known sign
leaves univariate polynomial inequalities. The supplied script checks
witnesses on the examples. It does not implement a general solver.

### Why test this last step?

For y = ±1 use formal operators with rows (1/2,y/2),(y/6,0).
These give nonnegative word probabilities through length four,
κ = 0 and g = 1/3 for the sign contrast. The recovered probability
of the alternating six-letter word is −1/1728. Equivalently, rescale
the off-diagonal entries to (g y/2,y/2). The inequalities force
g ≤ b(1+a) and g ≤ −a(1−b), with −1 ≤ a < 0 < b ≤ 1.
Their product gives g² ≤ 1/16. All short count cells can therefore
look valid even though the required process cannot exist.

## Why length four alone can fail

For hidden signs i,j and reported sign y use the joint probabilities

    D_y(i,j) = [1+k i j+y(u j+v i+h i j)]/4.

The chain is balanced, mean zero and g = uv. The length-four
polynomial has coefficients of degrees 2,3,4 equal to

    g L_4(k),     2g h(1+k),     g h²+g².

Take k = ±1/2, C = 52/2601, g = −C/L_4(k), h = −C L_4(k)/(1+k),
u = 1/10 and v = 10g. In each model |u|+|v|+|h| < 0.28 < 1−|k|.
Both polynomials have coefficients −C, 2C² and
1114048/158366590209. Since the five polynomials
(1+t)^j(1−t)^(4−j) are linearly independent, all five count cells
coincide. A second length of two reveals the different g values.
This example establishes neither failure for every single length
nor a minimum cost among all designs.
