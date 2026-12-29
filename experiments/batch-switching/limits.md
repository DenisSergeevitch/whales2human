# How many batches, and how accurate must their boundaries be?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study](README.md) · [Decision plan](plan.md) · [Sensitivity plan](limits-plan.md) ·
[Decision code](cost.py) · [Sensitivity code](edges.py)

## A finite decision with an abstention option

Fix the binary sign coding before inspecting observations. Each
independent repetition has two independent complete batches of length
two and two of length four. All have the same stationary mark law.
The input to [decide](cost.py) is a list of rows of four positive
counts in that order. Adjacent blocks from one chain need not be
independent. There is no claim of finite risk control for that design.

Let a,b denote the **sums of signs** in the two length-m batches,
computed from counts as twice the count minus m. Define

    U_m = (a²+b²−2m)/4 − (m−1)ab/(2m),
    T₁ = U₂ / 2,    T₂ = (U₄−3U₂) / 15.

Because E[ab] = m²μ², E[U_m] = D(m) without knowing the sign mean μ.
The 225 count quadruples give exact maximum absolute scores 2 and
15 before scaling. For q in {1,2} and s in {−1,1}, average over
r = 1,…,16 the products across repetitions of

    1 + 2^(−r) s T_q.

Reject the hypothesis E[s T_q] ≤ 0 if that average reaches 80 at
the fixed budget. Require a direction for both q. Multiply the
accepted signs to get sign κ, otherwise abstain. A zero return from
the program means abstention. Each product is nonnegative with null
expectation at most one by independence, so each false rejection has
probability at most 1/80. The four tests together cost at most 0.05.
This includes either kind of tie. Dependence between the two scores
is harmless. The argument follows standard
[bounded-mean betting](https://doi.org/10.1093/jrsssb/qkad009).
Transfer from κ to λ needs the [detection condition](proof.md).

For power use the true direction s and minimize the expected reciprocal
of a factor over the grid, giving ρ for that score. Failure of its
mixture to reach 80 forces the best product below 1280. Markov's
inequality for that reciprocal product gives failure probability at
most 1280 ρ^N. Opposite directions cannot both pass, since a product
above one requires a positive sum of its signed scores by log(1+t) ≤ t.
Thus N ≥ 10/(1−ρ) suffices for error below 0.1 in a direction if
ρ < 1. Take the larger ceiling. This certifies at least 80% correct
decisions. Rates used for this power bound never tune the test.

| True example | N for D(2) | N for J | Total marks at sufficient N |
| --- | ---: | ---: | ---: |
| Exact roles −1/2 | 124 | 1,609 | 19,308 |
| Exact roles +1/2 | 138 | 2,455 | 29,460 |
| Exact roles −1/9 | 2,472 | 756,152 | 9,073,824 |
| Positive 1/9 rival | 3,726 | 931,115 | 11,173,380 |
| Asymmetric | 8,235 | 926,484 | 11,117,808 |

These are sufficient budgets from exact rational expectations over
the possible count rows. They can be very conservative. A weak signal
can defeat the finite grid entirely. The clean test assumes correct
batch membership and the model. The remainder is the separate
[sensitivity analysis](limits-plan.md) prompted by the primary checks.

## A necessary cost in the weak cases

For balanced signs with zero centred second diagonal h, put
g = D(2), J = D(4)−3g. Direct expansion of the count polynomial gives
tables in increasing order of the number of positive marks,

    P₂ = ((1+g)/4, (1−g)/2, (1+g)/4),
    P₄ = (a,b,1−2a−2b,b,a),
    a = (1+3g+J+g²)/16,      b = (1−g²)/4.

Compare either weak example to a tie κ = 0 with the same g and
J = 0. It is feasible for |g| ≤ 1/4 by taking u = √|g|,
v = sign(g)u and h = 0 in the [joint emission family](proof.md).
The length-two tables coincide. In a length-four batch the Pearson
divergence of the alternative from the tie is

    χ² = J² [1/(128 a₀) + 1/(64 c₀)],

where a₀ and c₀ are the first and central cells of the tie. By
log t ≤ t−1 the relative entropy is at most χ². In N independent
repetitions with two such batches each the upper bound is 2Nχ².
Grouping outcomes by whether the procedure reports the correct
direction can only decrease relative entropy by the log-sum
inequality. Power ≥ 0.8 under the alternative and chance ≤ 0.05 of
this action at the tie therefore require at least

    0.8 log 16 + 0.2 log(4/19) > 1.9

in natural units. The lower bound increases with power and decreases
with false action probability in this range. [edges.py](edges.py)
bounds log 2 below by the first three positive terms in its series
at 1/3 and log(19/16) above by 3/16.

| Alternative | χ² per length-four batch | Necessary N | Sufficient N above |
| --- | ---: | ---: | ---: |
| Exact roles −1/9 | 11849/98513415 | 7,899 | 756,152 |
| Positive 1/9 rival | 3639241/39390669846 | 10,283 | 931,115 |

These limits concern the stated observation design with unknown
report errors. They do not apply if the analyst knows roles are exact.
For exact roles as κ approaches zero, g = κ and J = κ²(2+κ).
The necessary order is therefore |κ|⁻⁴. A fixed-budget test of each
normalized sample mean against ±√(2 log(80)/N) also suffices at this
order by Hoeffding's inequality. Indeed each null tail costs 1/80
and each missed direction costs ≤ 0.1 once its absolute mean exceeds
the threshold by √(2 log(10)/N). This [concentration argument](https://doi.org/10.1080/01621459.1963.10500830) uses a
different test from the fixed betting grid.

## One substituted mark

Suppose a batch at each length may have a single mark replaced with
probability at most ε. The choice may depend on the entire batch.
This models a boundary exchange preserving length. Multiple changes,
new counts and batches lost entirely require other assumptions.

With ε = 1/1000 the original check changed one count at a time.
The four worst movements in U₂ are (2,2,0,0), and in U₄−3U₂
they are (6,6,6,6). Coupling independent copies and telescoping gives
corrections 0.004 and 0.024 to the two population scores. At the
supplied nominal tables this certifies both signs for κ = ±1/2.
It fails to certify J for the two weak alternatives and the asymmetric
example. The asymmetric |J| is just below 0.024.

**A sharper calculation after this check.** Write D(m) =
E[(S²−m)/2]−m(m−1)μ²/2. Replacing one mark changes the first
quantity inside the expectation by at most 2(m−1). The difference
between the observed and clean sign means is at most 2ε/m. At
observed mean z the following correction therefore suffices,

    B_m = 2(m−1)ε (1+|z|+ε/m).

Use B₂ for D(2) and B₄+3B₂ for J. On the four balanced tables
these are 0.002001 and 0.0120045. On the asymmetric table they are
15207/7000000 and 182463/14000000. At these **particular supplied
population tables** all five signs remain certified. This does not
give finite contaminated-sample power or guarantee that every
possible perturbation of a clean model still allows certification.

## When different underlying laws can give identical observed tables

Here both models may undergo one-mark errors. Compare the same two
weak alternatives with balanced ties h = 0, κ = 0 and |q| ≤ 1/4,
where q replaces g. We optimize only over this family of ties.

For two count laws P,Q sum the absolute differences of their cumulative
probabilities across the cuts between consecutive counts. One flipped
mark crosses one cut. A common observed distribution therefore needs
ε at least half that sum. For the examples below the midpoint
(P+Q)/2 achieves the bound. At each cut send half the signed cumulative
difference to the adjacent count. The required outgoing mass at a
count must not exceed its probability in that source. The program
checks each capacity for both laws and lengths. It uses no second
move of an already transported observation.

When q = g this threshold is |J|/8. Now set δ = q−g, E = J−3δ,
F = g²−q². The two lower bounds from cuts are

    length 2     |δ|/4,
    length 4     (|E+F|+|E−3F|)/16 = max(|E−F|,2|F|)/8.

Since |g+q| ≤ 1/2, the F term cannot dominate the first bound.
E−F = J−(3−2g)δ+δ² decreases strictly over the allowed interval.
Its absolute value starts decreasing as δ moves from zero in the
direction of J. The minimum of the larger bound occurs where
E−F = 2δ, or (5−2g)δ−δ² = J. In both cases the intersection lies
inside the interval. Any smaller |δ| leaves the second bound too
large. Any larger |δ| increases the first. The exact intersection
is feasible too, by continuity of the flows and the strict capacity
margins. In particular |δ|/4 < 0.002 while every input cell at
these parameters exceeds 0.01.

| Alternative | Threshold at fixed g | Optimized threshold in this tie family |
| --- | ---: | ---: |
| Exact roles −1/9 | 17/5832 | [0.001117320817, 0.001117320818] |
| Positive 1/9 rival | 19/7200 | [0.001018075649, 0.001018075650] |

A probability near one affected batch in a thousand can thus erase
the distinction from a tie **for some observed tables**, even with
unlimited independent repetitions. These are sharp thresholds within
the specified comparison family. Other mechanisms might fail sooner.
A count transport need not arise from a single physical delay process
on one continuous stream.
