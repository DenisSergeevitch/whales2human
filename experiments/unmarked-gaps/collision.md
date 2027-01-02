# If the intervals are iid, independent of what?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Two models have the same registration rate, the same marginal iid
sequence law of true intervals, and the same three clock moments.
Their true transition eigenvalues have opposite signs.** One model
violates a specific [common-clock assumption](common-plan.md#proposed-identification-argument).
Its true interval length carries information about whether the role
just changed. This does not contradict the [recovery result](common.md)
when intervals are also independent of the hidden transitions and
the observation process.

## Independent calculation under the assumptions

Use the notation in the [plan](common-plan.md). Write N = (I−F)⁻¹
for the sum of missed transitions including zero misses, Q = ND
for the retained transition matrix and α for its stationary row.
Then α N (I−P) = 0 and α N D 1 = 1. Hence α N = π/ρ where π is
the stationary row for the true chain. At a stationary registered
start the mean gap is m = μ/ρ, taking the clock scale as the unit.

Use coordinates diagonalizing Q, with first right eigenvector 1
and first left row α. Write N in these coordinates as

    [ a  b ]
    [ c  d ]      a = 1/ρ,    Q = diag(1,κ).

The weighted gap matrix is B = μ N Q. The centered gap divided by m
has matrix

    B/m − Q = [ 0   κb/a        ]
              [ c/a κ(d/a − 1)  ].

Independent endpoint errors disappear in expectation when selected
gaps have no common endpoint. Every skipped gap inserts a Q.
Normalize the measured moments by setting A = c₂/m², C = c₃/m²,
Z = t/m³. Multiplication gives

    A = κ²bc/a²,    C = κA,    Z = Aκ²(d/a−1).

So if A is nonzero, κ = C/A and

    L = det(N)/a² = 1 + (Z−A²)/(κ²A) > 0,
    1−λ = tr[N⁻¹(I−Q)] = ρ(1−κ)/L.

This verifies the scale-free formula independently. A zero triple
alone does not prevent recovery. A nearly zero covariance makes
the calculation potentially unstable from sample estimates.

[collision.py](collision.py) solves two scalar first-step equations
per final state, enumerates all 64 retained role histories of length
six and integrates the error monomials over all 64 histories of
timestamp shifts ±1/4. It checks the raw products and then centers
them. The adjacent endpoint-error covariance is −1/16, while the
chosen products lose all error terms. In the 729 models of the
[planned grid](common-plan.md#falsification-checks) 79 had κ = 0.
A further 78 had blind time moments. All 572 informative cases gave
the exact eigenvalue, including 184 true ties and 18 cases where κ
had the opposite sign.

## A collision with iid true intervals

For a two-state chain, use an independent coin of probability
p = 49/100 at each step to decide whether to flip the current role.
Start in the uniform distribution. Detect a transition with the
following probabilities, indexed by old role then new role.

    [ 3/4  1/2 ]
    [ 1/3  1/4 ]

Let W equal 0.9951 on a repeat and 1.0051 on a flip. The true
intervals are iid with mean one, since the flips are iid. Their
conditional means depend on the transition. With ⊙ denoting
entrywise multiplication, the first-step equations now give

    Q = D + F Q,
    B = D ⊙ W + (F ⊙ W) Q + F B.

Construct a second system with H = Q B⁻¹,
F′ = I−H, D′ = H Q, P′ = F′ + D′. In this example F′ and D′ are
strictly positive and P′ has row sums one. Draw the same two
duration values with the same probabilities as before, independently
of every transition and detection. Then the retained kernel is again
Q and the weighted first moment is H⁻¹ Q = B. The mean is unchanged.
Both models have ρ = 551/1200. All products involving each selected
gap once on disjoint endpoint sets have equal expectations. The
calculation still works with the same independent timestamp errors.

The three centered moments are all nonzero. The true eigenvalues are
**1/50** and **−1036951/9255499**. The formula returns the second
value in both models. The construction matches these moments and
the *true* interval law. It makes no claim that the full law of
reported times agrees. The first model violates conditional timing
independence even though collecting a separate sample of true
durations alone would not reveal the problem.

## Search record and replay

This is a synthetic stress test. The additional search followed
the derivation and a first collision with eigenvalues 1/3 and
613/2013, both positive. That first pair used p = 1/3, a duration
difference of .03 and the same detection probabilities.

The sign search used three detection tables in row order,
(3/4,1/2,1/3,1/4), (.8,.2,.4,.6), (.7,.3,.2,.5).
For each table use p in .49, .495, .499, .501, .505, .51.
For each p use a duration difference s of .03, .02, .01, .005,
.002, .001, .05, .1, trying both signs in that order. Repeat and
flip durations are 1−ps and 1+(1−p)s. Of 288 trials, 235 gave
strictly positive systems with three nonzero moments. Eighty-five
had opposite signs. The example above came first and maximized the
smaller absolute eigenvalue among these trials. These are counts
of deliberate examples, with no frequency interpretation.

From the repository root, using Python 3.12 standard library only,

```sh
python3 -IB experiments/unmarked-gaps/collision.py
```

All comparisons use fractions. The script prints the grid totals,
first example and exact moments. No source recordings are required.
