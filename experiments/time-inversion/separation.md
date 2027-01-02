# Identical complete timing laws with different true change rates

[T-4472](https://github.com/DenisSergeevitch/whales2human/pull/4472)
· [Inversion and upper bound](proof.md) · [Code](check.py)
· [Verification output](results.txt)

## A common measured law

Use the notation of the [proof](proof.md). The measured A and B have
the form

    A = [ 1+a    −a  ]      B = [ a U   −a u ],
        [  −b   1+b  ]          [−b v    b V ].

Take positive x,y with x+y = u+v = s₀, and a valid chain and
retentions from A,B. The true means are μ = [[x,v],[u,y]].
All examples use the same emission matrix E, with rows

    (1/2, 1/3, 1/6) and (1/6, 1/3, 1/2).

Each retained row thus has all three mark categories. Set the
conditional transform of a true time at transition i,j to

    (1 + s (s₀−μ_ij)) / (1 + s s₀ + s² ℓ),
    ℓ = x y (UV−uv) / (UV−xy).

Require ℓ > 0 and ℓ ≤ μ_ij(s₀−μ_ij) on each entry. These inequalities
give two positive roots m ≤ n of t²−s₀ t+ℓ = 0 and place every mean
between them. For m < n use exponentials of means m,n with probabilities
(n−μ_ij)/(n−m) and (μ_ij−m)/(n−m). Multiplying their transforms by the
common denominator (1+s m)(1+s n) recovers the numerator above. At
equal roots use the one exponential. This gives honest positive times
of finite means, with independent draws given the role path.

Multiply the transform on each entry by P_ij to form L(s). Then

    L(s) = (A + N + s B)⁻¹ D⁻¹,     N = D⁻¹(I−D).

To verify, at s = 0 we have A+N = D⁻¹ P⁻¹. The diagonal entries
of A+N are aU/x and bV/y and its off-diagonals are −a and −b.
In the determinant of A+N+sB both products have the same linear
factor coefficient s₀. Dividing by the constant determinant gives
1+s s₀+s² ℓ. In the adjugate each entry is multiplied by
1+s(s₀−μ_ij). The columns of D⁻¹ only rescale constants. This proves
the identity. [check.py](check.py) also compares the constant, linear
and quadratic matrix coefficients directly for every case.

Consequently G(s) = (A+sB)⁻¹ at **every** s ≥ 0. Uniqueness of
Laplace transforms identifies the joint distribution of each retained
time and the next retained state conditional on the present state.
At a retained step the future depends only on the current state.
The stationary retained state, kernel G and mark matrix E therefore
specify the entire law of every finite sequence of recorded marks and
elapsed times. This is stronger than equality of means. No independent
knowledge of individual true step times is supplied.

## Orientation without known coverage

Take a = −4, b = −12, U = 3/20, V = 1/5, u = 1/4 and v = 3/4.
Compare (x,y) = (v,u) with (u,v). Each time law reduces to one
exponential per transition. The first depends on the originating
state only, the second on the destination only. The coverage and
change rates are respectively

    C = 1/3,   σ = 8/21,
    C = 5/17,  σ = 220/357.

Their change probabilities differ by 4/17. Knowing which endpoint
matters, or knowing C, would distinguish them.

## Two additive examples with known coverage

In each row, compare the two x choices, with y = u+v−x.
The [exact calculations](results.txt) include all retentions and
transition probabilities.

| a, b | U, V | u, v | x choices | Common C | Two σ values |
| --- | --- | --- | --- | --- | --- |
| −3, −12 | 3/20, 9/20 | 1/5, 4/5 | 1/4, 1/2 | 25/48 | 5/8 and 35/146 |
| 6, 1 | 3/5, 12/5 | 1/2, 1/2 | 1/5, 1/2 | 7/24 | 1/4 and 19/238 |

The first case puts the change fraction on different sides of 1/2.
Both underlying λ values are negative. In the second case both are
positive. In each case the two true role shares also differ. Neither
example reverses the sign relative to independent roles at the same
true shares.

## Sharp family at half coverage

Let 0 < e ≤ 1/10 and put z = e(1−e). Take

    a = −2/(1−4e/3),   b = −3/(2e),
    u = e,   v = 1−e,   U = e/2,   V = (1−e)/2.

Then c = ab/(a+b) = −2. Compare the following two laws.

| | First | Second |
| --- | --- | --- |
| x, y | e, 1−e | 1/2, 1/2 |
| r₀, r₁ | 1/2, 1/2 | e, 1−e |
| d₀ | 1−4e/3 | (1−4e/3)/(2−2e) |
| d₁ | 4e/3 | 2/3 |
| P₀₁, P₁₀ | 2/3, 2/3 | e/(1−z), (1−e)/(1−z) |
| ℓ | z | 3z/[4(1−z)] |
| σ | 2/3 | 2z/(1−z) |

All retentions and transitions are strictly between 0 and 1.
For the second chain the two diagonal probabilities are
(1−e)²/(1−z) and e²/(1−z), so neither vanishes. Both r sums are
one, hence C = 1/2 in both laws. In each case 0 < ℓ ≤ z ≤ 1/4.
The transform construction applies. The first law has pure
destination timing while the second uses additive means. As e
decreases to zero the difference in change rates tends to **2/3**.
No zero probability or singular endpoint is used in the examples.

## One million observations can still be insufficient

The inversion assumes exact population moments. Even in the narrower
class with a single common mean for all transitions and known C,
there is no uniform finite-sample guarantee without further conditions.
Take the sharp pair at e = 1/10. The two change rates differ by
128/273, more than 0.2. At every **true** step independently replace
the duration with probability η by a positive duration of mean

    [1−(1−η) μ_ij] / η.

One can use an exponential of this mean. Both modified laws now
have conditional mean one for every transition. Retention, labels
and true transition probabilities are unchanged. The timing laws
need only have equal means here. They need not be identical.

Couple each modified process to its own original process by sharing
the true path, all marks and the unreplaced durations. In a stationary
retained gap the expected number of true steps is 1/C. Indeed
w (I−P M)⁻¹ 1 = π 1/C. Thus a window of n retained marks is altered
with probability at most η(n−1)/C by the union bound. The originals
have identical observations. By the triangle inequality the two
modified observed laws are at total variation distance at most
4η(n−1) for C = 1/2.

No estimate can be within 0.1 of both rates at once. The sum of
the two success probabilities is at most one plus that distance,
since the success events are disjoint in the sample space with any
randomization included. At n = 1,000,000 and η = 10⁻⁹ the smaller
success probability is at most **0.501999998**. Making η still
smaller works for any fixed n. This example uses extreme tails.
It is a reason to require separate tail controls before using mean
waiting times in practice. It does not assert such tails in whales.
