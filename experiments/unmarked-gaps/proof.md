# T-4102 · What is identifiable from the clock?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Question and replay](README.md) · [Examples and failures](limits.md)
· [Methods and credit](../../SOURCES.md#s4102m-unmarked-gaps)

## A sign transfer that does not require caller labels

In one regime let P be the stationary irreducible transition matrix of
two latent roles at true starts. Let π be their shares, λ = tr(P)−1 and
R be diagonal with the two retention probabilities in (0,1]. Conditional
on the roles, a step ending in j is retained independently with probability
R_jj. Put F = P(I−R), D = P R. The retained transition is

    Q = (I−F)⁻¹ D,    w = πR/(πR1),     κ = det Q = λ det R/det(I−F).

The geometric sum accounts for unobserved steps. Check wQ=w using
π(I−F)=πR. Since F has spectral radius below one, the denominator is
positive. Hence κ and λ have the same sign. The true rate of change is
2π₁π₂(1−λ). This compares against independent roles at the same shares,
not against an equal split. The sign transfer is used in
[#4092](https://github.com/DenisSergeevitch/whales2human/pull/4092).
Here we observe **none** of those roles or marks.

Use the [sampling conditions](plan.md#model) throughout. The regime
is fixed for a complete window, chosen at a stationary retained index
without regard to duration, and may vary arbitrarily between windows.
A fixed *time* interval admitting only fast enough windows can bias the
law. Assume no extra records, correct order, and independent true
durations conditional on the role transitions, also independent of
retention given those transitions. Allow a constant origin, a positive
time scale, and independent identically distributed timestamp errors
per regime. Preserve order and positivity of recorded gaps. Errors are
independent of all underlying variables. Require the moments used here
to exist, including across regimes.

## Two differences

For a gap from retained start i to i+1, let X_i be its recorded duration
or the bounded score two to the negative recorded duration, in a fixed
unit. For a single regime let B be Q weighted entrywise by the conditional
mean of X on that retained transition. This integrates over duration,
missed steps and errors at both endpoints. When selected gaps have no
shared timestamps, products can be evaluated by replacing each selected
Q with B in the ordinary transition product, between row w and column 1.
This follows by conditioning on the retained path. A common endpoint
makes this replacement invalid for adjacent scores.

In coordinates where Q is diag(1,κ), with first basis column 1 and
second column centred under w, write

    B = [ μ  u ]
        [ v  d ].

The boundary vectors select the first coordinate. At lag l ≥ 2 the
score covariance within this regime is g κ^(l−1), g=uv. The familiar
geometric covariance alone does not identify a mixture. In particular
a pooled covariance may include between-regime differences in μ.

Let Z_i = X_i−X_{i+1}. Its two-step operator is

    A = B Q − Q B = (1−κ) [ 0   −u ]
                           [ v    0 ].

This follows by linearity, with only **one** score selected from a
difference in any expanded term. Separate the starts of different
differences by at least three indices to avoid shared timestamps.
The conditional mean of Z_i is zero. For j≥1 the **negative** expected
product of Z_0 and Z_{j+2} is the negative first diagonal entry of
A Q^j A. Averaging over regimes therefore gives

    m_j = E[(1−κ)² g κ^j].

Nine starts supply m_1 through m_4. Each contributing window gets
the same weight at every offset. No pooled mean needs to be fitted.

### When is g nonnegative?

Under the first plan, duration laws are the same in both directions
of each true transition. A two-state stationary chain is reversible.
The probability of a retained path between endpoints is proportional
to the true stationary path probability multiplied by the two endpoint
retention probabilities and all interior miss probabilities. Reversal
preserves this weight and the conditional duration law. The difference
of the iid endpoint errors has the same distribution in both directions.
Thus diag(w) B is symmetric. Choosing an orthonormal basis for weights
w makes u=v, so g = Var_w(B1) ≥ 0. A nonzero g requires the two
expected scores given the starting role to differ.

For iid true gaps of positive mean, let h be the column of expected
elapsed gaps to the next retention given starting role. If h were
constant, the recursion h = mean × 1 + P(I−R) h would require that
P R 1 be constant. That is impossible for unequal retention and
nonzero λ. For the exponential score take z equal to the expected
score of one true gap, 0<z<1. Before timestamp noise the recursion
is h = z P[R1 + (I−R)h]. A constant h would again require P R 1
constant since h<1. Integrating the two independent timestamp errors
multiplies h by the same positive factor. In this example unequal
detection makes the sign visible. With equal retention or λ=0 the
iid example carries no signal through these moments.

### Which mixture must be present?

Let H have rows (m₁,m₂) and (m₂,m₃). For any real c,d,

    (c,d) H (c,d)ᵀ = E[(1−κ)² g κ (c+dκ)²].

If g≥0, a negative determinant forces positive mass on **both** signs.
It is enough to exhibit two quadratic forms with opposite signs.
A semidefinite H does not exclude both signs. For example, start with
two distinct positive informative roots, giving a positive definite H.
A sufficiently small negative component preserves positive definiteness.
A single informative regime gives sign(m₁)=sign(λ) and m₂/m₁=κ when
m₁ is nonzero. A zero denominator calls for abstention.

## Four differences remove the duration symmetry assumption

After the first test failed on asymmetric durations, the
[second plan](four-plan.md) retained the other conditions. Let

    s_j = E[Z_0 Z_3 Z_6 Z_{9+j}],    j = 0,…,4.

These use 16 consecutive starts. For a single regime the first entry
of A Q A Q A Q^(1+j) A is the product of the corresponding pair
entries. The off-diagonal A forces the path in this coordinate system
to alternate. In the middle stretch it is in the first coordinate,
where Q acts as the identity. Consequently

    s_j = E[W κ^j],   W = (1−κ)^4 g² κ² ≥ 0.

The four differences are generally dependent. The factorization
results from the two-dimensional transfer law. A larger separation
between the middle differences gives the same answer. The planned
check at separation five uses 18 starts, since its last selected
timestamp is index 17. This is a separate synthetic check. The
16-start design uses separation three only.

The same determinant rule now applies to s₁,s₂,s₃ even when g is
negative. Zero weights hide regimes. A change of error law inside
a window, latent state memory beyond the two roles, or timing errors
shared between the selected endpoints can defeat the factorization.

### Certifying the informative support

A further consequence found during independent review uses s₀ through
s₄ and needs no prior bound of two regimes. Define the Gram matrix
with rows (s₀,s₁) and (s₁,s₂). If nonsingular, solve

    Gram (a,b)ᵀ = −(s₂,s₃)ᵀ.
    s₄ + a s₂ + b s₃ = E[W (κ²+bκ+a)²].

A zero residual forces every positive-weight regime almost surely to
lie at a root. Nonsingularity requires two distinct roots. A strictly
positive residual excludes support on at most two informative roots.
A negative residual contradicts the assumptions. Exact equalities here
are population checks. In a singular case a positive s₀ with zero Gram
determinant gives just one weighted value s₁/s₀, and s₀=0 reveals none.

For two recovered roots x and y, the weighted mass at x is
(s₁−y s₀)/(x−y). The two-factor method, if **assumed** to have two
distinct nonzero informative values, uses the recurrence
m_{j+2}=(x+y)m_{j+1}−xy m_j at j=1,2. Its weight at x is
(m₂−y m₁)/[x(x−y)]. Neither calculation gives regime frequencies.

The bounded score does imply weak lower bounds on shares. After
averaging endpoint errors independently for each gap, the two
adjacent conditional scores lie in [0,1]. Their covariance is g by
matrix multiplication. Thus |g|≤1/4 by Cauchy–Schwarz. This is a
theoretical pair with separately averaged errors. Actual adjacent
recorded scores share an error. For a nonzero recovered root x, divide
its W-weighted mass by x²(1−x)^4/16 for a lower bound on its share.
