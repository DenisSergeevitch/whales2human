# Identifying disagreement about a mark

[Question](../../theories/current/click-differences.md) ·
[observations](README.md) · [original plan](plan.md) ·
[correlation check](correlation.md)

## Remove a different timing trend on every pair

Let d be the differences between the gaps of the same call on two
lists, in milliseconds. Suppose for j from 0 to K−2,

    d_j = μ_j + a + b j + e_(j+1) − e_j.

The e terms are differences between displacement times on the two
lists. They may include picking, clock or path effects. The fixed
pattern μ can vary with date. The intercept a and slope b may depend
on the displacements. Apply second differences, then centre within
date. Ignoring constants, each entry of z is

    z_j = −e_j + 3e_(j+1) − 3e_(j+2) + e_(j+3).

The covariance S of z no longer contains a or b. All arguments below
apply to this matrix. If displacements at distinct positions are
uncorrelated, its entries are linear functions of the nonnegative
variances p₀ through p_(K−1). Equal
averaging of matrices preserves each linear condition with the same
weights on variances. It can hide an incompatible individual matrix.

## A sharp interval at five clicks

Put v = S₀₀, w = S₁₁, r = −S₀₁. Uncorrelated displacements imply

    v = p₀ + 9p₁ + 9p₂ + p₃
    w = p₁ + 9p₂ + 9p₃ + p₄
    r = 3p₁ + 9p₂ + 3p₃.

Fix a value x for p₂. Then p₁ + p₃ = t = r/3 − 3x, and

    0 ≤ p₁ ≤ (v − r/3 − 6x)/8
    0 ≤ p₃ ≤ (w − r/3 − 6x)/8.

We need x and t nonnegative, both caps nonnegative and their sum
at least t. These conditions are exactly

    max(0, (10r − 3v − 3w)/36) ≤ x
    x ≤ min(r/9, (3v−r)/18, (3w−r)/18).

Conversely, take p₁ as the smaller of t and its cap, p₃ as t−p₁,
and p₀ and p₄ from the first two equations. These are nonnegative.
Independent centred random signs times the square roots of the
variances realise the covariance. This proves sharpness, including
a witness at either endpoint. An empty interval is incompatible.
For a sample covariance this is a check of **sample moments**.
Even independent draws from a compatible population need not pass.

## Longer lists

With six clicks, z has three entries. Direct expansion gives

    3S₁₁ + S₀₁ + S₁₂ − 5S₀₂ = 0.

The six outer products of the click coefficient columns have rank
five. Their single ambiguity is a multiple of
(10, −2, 1, −1, 2, −10) added to p. Thus positive variances can
vary along this line. Nonnegativity can still restrict the interval.

With seven clicks, z has four entries. Recover

    p₃ = −S₀₃
    p₂ = S₀₂/3 − p₃               p₄ = S₁₃/3 − p₃
    p₁ = −S₀₁/3 − 3p₂ − p₃       p₅ = −S₂₃/3 − p₃ − 3p₄.

The first and last diagonal entries now give p₀ and p₆. The three
unused entries check the fit. Every variance must be nonnegative.
This is identification under the model, with no assurance of good
estimation from a few observed calls. [Exact elimination](compare.py)
checks all three ranks and tests for a nonnegative solution by
enumerating independent column bases. A feasible vector of minimal
support uses independent columns, since a dependence would allow an
adjustment setting at least one more component to zero.

## If positions can share errors

Set p₂ = 0 and suppose every remaining pairwise correlation has
absolute value at most ρ. A zero variance contributes no correlation.
Let P = z₀+z₁ and Q = z₀−z₁. Then P is the sum of
Y = (−e₀, 2e₁, −2e₃, e₄) and Q is its weighted sum with coefficients
h = (1, 2, −2, −1). Consider the measured ratio

    k = Var(Q)/Var(P) = (v+w+2r)/(v+w−2r).

A strictly positive lower endpoint above corresponds to k > 4,
including infinity when only the denominator vanishes. For finite
k > 4 every off-diagonal coefficient hᵢhⱼ − k in Var(Q) − k Var(P)
is negative. For fixed standard deviations s the largest value is
therefore bounded by setting all correlations of Y to −ρ. Such a
matrix is attainable through ρ = 1/3, since its eigenvalues are
1+ρ and 1−3ρ. For this choice the expression is

    (1+ρ) Σ (hᵢ²−k)sᵢ² − ρ (Σ hᵢsᵢ)² + ρ k (Σ sᵢ)².

Averaging s with its reversal preserves the sum, reduces the first
term's quadratic penalty and removes the second. Set s = (a,b,b,a).
For a nonzero vector the expression can reach zero only if

    [(k−1)a² + (k−4)b²] / (a+b)² ≤ 2kρ/(1+ρ).

The minimum on the left is (k−1)(k−4)/(2k−5), attained at
a:b = (k−4):(k−1). Hence the least possible cap for **the ratio** is

    ρ = (k−1)(k−4)/(3k²−5k−4).

It is below 1/3 and the displayed construction attains it. At infinite
k the cap is 1/3. Smaller caps give a positive definite correlation
matrix by strict diagonal dominance. At 1/3 take all s equal and all
correlations negative to get P constant with Q still varying.

## A stricter test of the complete matrix

For p₂ = 0 write M for the covariance of (z₀,−z₁), thus
M = [[v,r],[r,w]]. It must be X C Xᵀ, where C is the covariance of
(−e₀,e₁,e₃,−e₄). The columns of X are (1,0), (3,1), (1,3), (0,1).
A correlation cap on C is unaffected by the sign changes.

**Lower certificate.** Choose any symmetric H with trace(H M) = 0.
Put G = Xᵀ H X. Form D with G's diagonal and entries −ρ |Gᵢⱼ|
off the diagonal. If C respects the cap and has standard deviations
s, then trace(H M) = trace(G C) ≥ sᵀ D s. When D is positive definite
and M nonzero this is impossible. A single such H excludes the cap.

**Upper certificate.** Give a positive definite C that reproduces all
three entries and satisfies Cᵢⱼ² ≤ ρ² Cᵢᵢ Cⱼⱼ. Any such C works.
Our initial candidate uses the standard deviations and signs
suggested by D near singularity. Scale it to match the trace of M.
Since the first and fourth columns of X are the coordinate axes,
adding M − X C Xᵀ to that principal block corrects all three entries.
Check positivity and every inequality **after** the adjustment.

[certify.py](certify.py) searches with decimals and checks both
certificates as exact fractions. In [certify.txt](certify.txt) the
two caps are integers in units 10⁻⁸ and the other six values use 10⁻¹⁶.
Set H₀₀ = a, H₀₁ = −1 and H₁₁ = (2r−av)/w. Before scaling, the four
standard deviations are s₀,s₁,s₃,s₄ and the correlation between
components i and j is −rho times the sign of Gᵢⱼ. Zero rows in the
certificate columns have an independent construction from the first
section. [confirm.py](confirm.py) checks from the integers alone,
recounts the observations separately and verifies positivity by
expanding determinants. Search convergence is unnecessary once both
certificates pass. The initial 90 power iterations did not certify
one upper bound. With 600 iterations all exact checks passed.

## What is invisible?

Without constraints across positions, choose e₀ = −z₀ and e₄ = z₁,
with the other displacements zero in a five-click pair. This fits any
two centred contrasts. Conversely add j(4−j) times an arbitrary random
value to eⱼ. The resulting gap change is affine and can be absorbed
in a and b. The middle variance can grow without changing the contrasts.
Finally a mistake copied identically onto both records cancels even
before differencing. No estimate here determines the error variance on
a particular list or the precision of the original emission times.
