# Checks, sensitivity and testing cost

T-4281 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Result](README.md) · [Proof](proof.md) · [Initial plan](plan.md) ·
[Separate risk plan](risk-plan.md)

## Measuring shared difficulty

[recover.py](recover.py) uses a three-gap window with three possible
rate vectors. Number the rates 1/20, 1/5, 19/20 as 0, 1, 2.

| Rate indices | Probability | True adjacency flags |
| --- | ---: | --- |
| 010 | 1/3 | 000 |
| 021 | 1/6 | 010 |
| 222 | 1/2 | 111 |

This exercises the review stage on a constructed law. No hidden
Markov assumption is needed at that stage. Sampling one random gap
gives masses 5/18, 1/6, 5/9. Solving for the monic annihilating
polynomial from six moments including μ₀ and checking its complete
factorization gives the three nodes. The program checks supplied
exact factors. On a new law one would need a root solver.

The interpolated yes score for answers Y₁, Y₂ on one gap is

    2/135 − (10/27) Y₁ + (40/27) Y₁ Y₂.

Scores can leave [0,1]. Enumerating all 64 answer words at each
rate vector restores all eight joint probabilities exactly. The
probability of all three adjacencies is 1/2. Multiplying the
marginals gives 1/6. The code also tests seven smaller or repeated
supports, including only a single side of the threshold.

The [same run](recover.txt) tests interlaced K-point laws for
K = 2, 3, 4 and e = 1/5, 1/100. For each, the first unequal
single-gap experiment uses 2K−1 answers. At K = 3 and e = 1/100
even at this threshold the total variation distance is about
8.24 × 10⁻⁸ in the constructed example. Different node spacings
can give quite different values. Near-coincident rates have
ill-conditioned calibration. Exact rank arguments give no
numerical rank threshold for empirical data.

## Separate implementation and a deliberate failure

A second Codex worker read the proof and wrote
[a separate test](votes_audit.py) before seeing the first code.
See [their derivation](votes-check.md) and [output](votes_audit.txt).
It uses Markov regimes with λ = ±1/50, h = 3/40,000 and dependent
adjacency flags. For all 16 four-mark words the first two flags
have nonzero conditional covariance. It verifies the operator
reduction on 14,448 combinations representing 41,968 ordered
probabilities and interpolates all 128 joint word and flag
probabilities without error under dependent difficulties.

It then uses a common uniform random number across gaps for each
review round. This violates conditional independence between
gaps even at fixed rates, while preserving the answer law on each
gap separately. The error for word 0000 and flags 111 is about
+0.104. A single-gap calibration check can completely miss this
failure. The second worker also used other rates for both lower
bounds. These are independent implementations within one project,
not independent observations or external review.

## Sharp experiment on the two total-budget populations

Use the total-answer construction of the [proof](proof.md) with
r = 2, K = 3, e = 1/5, rates 1/20, 1/5, 19/20, and
λ_i = (2i−1)δ. The first grid uses δ = 1/200.

| Population | λ levels | Probabilities |
| --- | --- | --- |
| Both signs | −0.005, 0.015 | 1/4, 3/4 |
| Positive only | 0.005, 0.025 | 3/4, 1/4 |

The count contrast is in expectation at a given true level. Both
populations have the **same mean λ**. A mean cannot answer this
support question. The retention probabilities are (2/3)(1−λ_i).
The low masses at t = 2/3 are 1/6 each, and their derivatives
with respect to t are 5 and −6. All masses remain positive.

[The check](risk.py) names gaps by order of first use. The 2, 8,
40, 240 and 1,664 possible ordered histories of one through five
answers all agree between the populations. This includes revisiting
an earlier gap. With six answers, two on each of three gaps,
the absolute probability difference on **each** answer string is

    g = 2,187 / 16,000,000,000.

More generally, on the grid in the proof, with b_K its final
barycentric coefficient and n = 2r−1, the absolute difference is

    g = n! (2δ)^n (2/(3 b_K))^n / 2^(n−1).

Indeed the product has leading coefficient of that magnitude
before the grid factor n!(2δ)^n / 2^(n−1). Each no contributes
a minus sign to the highest power on its gap. The lower powers
cancel. The total variation (TV) at B answers is 2^(B−1)g.

## Why a fixed policy is optimal for this example

This argument was added after the allocation search. Suppose
N−1 ≥ n. Look at a deterministic adaptive policy, conditioning
on a fixed marked word. At B = n(K−1), a leaf can differ in
probability between these worlds **only** if it requests exactly
K−1 answers on each of n gaps. Name those gaps in order of first
use. Write their answers, in order within each gap, in a table
with n rows and K−1 columns.

This maps the informative leaves injectively into the outcomes
of a fixed experiment reading all entries of such a table. Run
the adaptive policy on a proposed table to see why. Each next
requested position is determined by previous answers. Supply a
new row on first use and otherwise use the next unused column
of the appropriate row. A table corresponding to an informative
leaf reconstructs exactly that leaf. If a policy would step
outside the table, its leaf cannot be informative. Moreover,
the two probabilities of each informative leaf are the two
probabilities of its table. The construction has independent
identically distributed gaps given the regime and their laws
are independent of the retained word.

Thus summing |p−q|/2, (p−q)²/q or (p−q)²/p over leaves gives at
most the corresponding sum over all tables. All the compared
probabilities are positive. Randomization and use of marks do
not increase these bounds. Keep the seed and marks as part of
the experiment and average the conditional sums. Discarding
information cannot help any test. This optimality concerns the
specific pair of populations, not a general policy for estimating
an unknown response distribution.

As a second calculation, [risk.py](risk.py) enumerates unordered
lists of answer counts within previously visited gaps. For each
of the three objectives the value of a state is the greater of
the leaf contribution and the largest sum of the two successor
values over the next legal questions. The probabilities at a
state refer to one ordered history. There is no binomial factor
in that recursion. It checks both parents' probability sums at
every split. All three optima at B = 6 coincide with explicit
enumeration of all 64 fixed table outcomes. The run with at most
five reviews of a gap visits 268 states including the initial
state. Removing this repeat limit does not improve the optima.

## How many independent windows might still be insufficient?

Write P and Q here for the two laws of a transcript. Let v be
the maximum one-window TV and c the smaller of the two directional
maxima of chi-squared divergence. Use that direction throughout.
Both testing errors at most 5% require TV ≥ 0.9 by considering the
event that the test chooses the first law.

For W independent fresh windows, the policy in any one window
may depend on completed previous transcripts. The TV of the
experiment is at most Wv by replacing windows one at a time,
or by coupling until the first disagreement. For the other bound,
the conditional second moment under Q of the next likelihood ratio
P/Q is at most 1+c for every past transcript. Iterated conditioning
bounds the second moment of the product by (1+c)^W. Cauchy–Schwarz
then gives

    TV ≤ (1/2) sqrt((1+c)^W − 1).

If Wc ≤ 1, the right side is at most sqrt(exp(1)−1)/2 < 0.9.
So W must exceed 1/c. Queries on earlier windows are finished
before moving on. At this budget a fixed table also gives a direct
domination argument. No adaptive improvement in one window is
needed for the following conservative lower bounds.

| δ | v | c, rounded | W needed by TV | W needed by second moment |
| --- | ---: | ---: | ---: | ---: |
| 1/200 | 0.000004374 | 7.20860 × 10⁻¹⁰ | 205,762 | 1,387,232,547 |
| 1/400 | 0.00000054675 | 1.22250 × 10⁻¹¹ | 1,646,091 | 81,799,679,828 |

[Exact computation and formatted output](risk.txt). Integer bounds
use the unrounded rational values. The one-million-window proposal
fails on both grids. These are necessary counts for distinguishing
specified synthetic populations with the answer budget, even with
their laws given. They are not sufficient counts or estimates for
existing recordings. No lower bound on distance from a neutral
level was imposed. Halving the grid spacing divides v by eight and
increases the stronger lower bound almost 59-fold.
