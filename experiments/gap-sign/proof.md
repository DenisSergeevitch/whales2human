# T-4044 · Proof and verification of the information bounds

[Question](../../theories/current/gap-sign.md) · [Results and replay](README.md)
· [Methods and credit](../../SOURCES.md#s4044m-decision-bounds)

## A sign without dividing by the correlation

Use the [planned observation law](plan.md#fixed-finite-procedure).
Rows index the previous true role and columns the new role. Given
the previous role, F is the joint probability matrix of a step and
a miss on both recorders. D_m is its counterpart for recording mark m.
Write D = Σ D_m and P = F + D. Conditional on the true role chain,
steps use independent draws. By eventual detection, the next retained
mark has transition matrix M_m = (I−F)⁻¹ D_m including any previous
misses. Let Q = Σ M_m and let w be the stationary row at retained
starts. Then P = I + (I−F)(Q−I).

Here X and Y are ±1 functions on marks. Set u = E X₀, v = E Y₁,
sᵢ = E X₀Yᵢ. Expectations use retained starts including those that
precede or follow a miss. Let A indicate no intervening true start
between records 0 and 1. Define

    g = s₁ − uv      c = s₂ − uv      d = E[(X₀−u)(Y₁−v) A].

For any f put M[f] = Σ f(m) M_m. The row U = w M[X−u] sums to
zero. The column V = M[Y−v] 1 has wV = 0. Thus

    g = UV         c = UQV         d = U(I−F)V.

The last expression replaces the second marked step by D_m because
of A. On the one-dimensional space of zero-sum rows P acts by its
second eigenvalue λ = 1−a−b for the two true switching probabilities.
On columns centered under w, Q acts by its second eigenvalue k.
Consequently λg = g + (k−1)d and c = kg, so

    λ g² = g² + (c−g)d.

This is the identity from [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
with the denominator cleared. It holds also at g = 0, where it
provides no sign.

### Spending a check on a selected gap

Use two new, mutually independent reference draws from the same
population, independent of the candidate. Keep the candidate when
its X₀ differs from the first reference's X₀ and its Y₁ from the
second reference's Y₁. Given the candidate, acceptance has probability
(1−uX₀)(1−vY₁)/4. Thus its unconditional probability is h/4 where
h = 1−u²−v²+uv s₁. On accepted gaps let Z = X₀Y₁(2A−1) and ρ denote
its conditional mean. For h > 0,

    hρ = E[(X₀−u)(Y₁−v)(2A−1)] = 2d−g
    2 λ g² = 2g² − (s₁−s₂)(g+hρ).

The reference draws implement centering without learning either
mean from the checked gaps. The two endpoints must stay linked to
the answer. Using unrelated references for the two comparisons is
essential to the displayed factorization.

## Finite error and power

Fix m, n and the K contrasts in advance. Use m independent stationary
triples, one per unit, to estimate the four means for every contrast.
The signed sample means lie in [−1,1]. By [Hoeffding's inequality](../../SOURCES.md#s4044m-decision-bounds)
and a union bound, the probability of missing any mean with radius
√(r/m) is at most 8K exp(−r/2). No independence among the four
entries or among the K contrasts is needed. The event covers the
contrast with largest observed absolute covariance too.

Given calibration, the first n accepted outcomes from an indefinitely
extended sequence of fresh blocks are independent with the stated
conditional law. This follows by summing the probabilities over each
run of rejected blocks. The actual rule can only drop declarations
from this experiment by stopping at 8n screens or on uncertainty.
If acceptance is impossible it always abstains. Otherwise the audit
mean has failure probability ≤ 2 exp(−9/2) at radius √(9/n).
These guarantees assume correct answers whenever used. The power
calculation requires complete verification.

If both sets of intervals cover, elementary interval arithmetic
encloses the signed polynomial. Require g to exclude zero and h
to be strictly positive. A sign requires strict separation of the
final interval from zero. The unconditional probability of the wrong
sign, or of any sign at a tie, is at most

    8K exp(−r/2) + 2 exp(−9/2) < .05

for (K,r) = (1,12) or (4,15). This gives no guarantee conditional on
declaring. Do not select between these two procedures after scoring.

For the [constructed family](plan.md#constructed-family), require all
calibration centers within √(s/n) of truth at m = n, with s = 10
or 12 respectively. Require the report contrast to win throughout
that box. Its acceptance probability is then 1/4. The chance of
fewer than n acceptances in 8n blocks is at most exp(−n/4) by
Hoeffding. Require the audit center within √(6/n). Expand both
center ranges by the test radii. If the polynomial keeps the desired
sign throughout, the probability of correctly declaring is at least

    1 − 8K exp(−s/2) − 2 exp(−3) − exp(−n/4) > .8    for n ≥ 64.

Larger n gives nested ranges even after upward rounding. Addition,
subtraction, multiplication, squaring and clipping preserve inclusion.
Thus the strict winner and sign tests persist as n increases. This
justifies bisection for this certificate alone. Binomial tail cutoffs
and actual powers may jump.

## Why verification gets expensive

Let J have all entries 1/2, L = I−J, k = −1/4, F = J/2+(1−z)L and
D = J/2+kzL. Use z = 3/5, 11/10 against z₀ = 4/5. Then λ = 1−(1−k)z
and Q = J+kL in all three laws. The true chain and Q are symmetric.
There is one binary report per retained start with accuracy p and
contrast t = 2p−1. Detector status is independent. Even on joint
detections there is only one informative bit. All visible strings
have the same law across z, whatever the list lengths. With the
report as both features,

    u = v = 0      s₁ = k t²      s₂ = k² t²      h = 1
    d = k z t²     ρ = (2z−1) k t².

Indeed each label multiplies the signed role mean by t, and A
replaces Q by D on the first step. With the marked law known, use
all fresh pairs. The count of Z = +1 is binomial with probability
(1+ρ)/2, increasing with λ. The extreme tails at the tie give the
two numerical comparisons in the [replay](README.md).

### Information in a decision

Compare an alternative with the tie. For the event of declaring
that alternative's sign, probability ≥ .8 versus ≤ .05 requires
relative entropy at least kl(.8,.05) by grouping transcripts into
this event and its complement and applying the log-sum inequality.
Here kl is the Bernoulli divergence in nats. The requirement exceeds
1.9 since kl(.8,.05) = (14 log 2 − log(19/16))/5. Use the first
three terms of the positive series for 2 atanh(1/3) and log(19/16) ≤ 3/16.

All marks are free and have the same law. At a fixed transcript the
query or stop kernel also agrees under the two hypotheses. Thus by
the chain rule the total divergence is the alternative expectation
of the sum of conditional divergences for new answers. A repeated
query contributes zero. This argument allows adaptive choices and
early stopping within the specified finite lists. It is the usual
[change of measure](../../SOURCES.md#s4044m-decision-bounds), with
conditional answers that can depend on previous queries.

For probabilities P₁,P₀ strictly inside (0,1), bound the divergence by

    B(P₁,P₀) = (P₁−P₀)² / (2 min{P₁(1−P₁), P₀(1−P₀)}).

Taylor-expand kl in its first argument about the second. Its second
derivative is the reciprocal Bernoulli variance, largest at an endpoint.
B is separately convex in each argument. For instance, twice the term
with first variance in the denominator equals
P₀²/P₁ + (1−P₀)²/(1−P₁) − 1. Exchange indices for the other term and
take their maximum. Hence it suffices to check corners of a rectangle,
even after adding an affine function of P₁.

### Conditioning on the full lists

At an unqueried edge split the list in two. In each half compute the
signed role mean at the cut from that half's observations alone,
using the stationary prior. Write W for the product of those means.
Joining through D gives the numerator for A = 1, joining through Q
gives the denominator. The common factors cancel, leaving

    P_z(A = 1 | observed history) = (1/2 + kz W) / (1 + k W).

For fresh isolated pairs the product is ±t² according to report
agreement. Maximize B over the same agreement in both models.
For a list, a known adjacent edge uses 2D and a known nonadjacent
one 2(Q−D), because both have probability 1/2 before the next report.
These matrices and Q are symmetric stochastic. They propagate a
signed mean by the multipliers 2kz, 2k(1−z) or k respectively in either
direction. A new report x = ±1 sends a predicted mean m to
(m+tx)/(1+mtx) by Bayes' rule.

Let γ be the largest absolute multiplier. Starting from zero at a
list boundary, absolute posterior means never exceed the nonnegative
fixed point b = (t+γb)/(1+tγb). The update is increasing in m,
with worst magnitude when report and prediction agree. The original
bound uses |W| ≤ b² separately in each law. The first refinement
uses the same nearest three labels and intervening flags per side
under the two laws. The next uses four. Start before the outer label
in [−γb,γb], or at zero if the list ends earlier. Propagate both
endpoints, sort after negative multipliers, then combine the two
intervals. This covers all more distant information even if queries
on opposite sides were interleaved. Conditional on marks and answers,
the policy supplies no further likelihood ratio.

### Charging for past answers

A high conditional information value may require nearby gaps to be
known already. For each alternative separately, let V sum the
nonnegative [weights generated in memory](cost.py) over every window of one, two or
three consecutive edges in every list. The [encoding](README.md#checking-the-weights)
uses observed report agreement and query state. Initially V = 0.
At each new query let Δ₁ and Δ₂ be the changes after an adjacent
or nonadjacent answer. Only windows containing the query can change.
Check, for each permitted local history,

    B(P₁,P₀) + P₁ Δ₁ + (1−P₁) Δ₂ ≤ U.

The last two terms are the conditional expected change under the
alternative. Summing and taking expectations leaves the expected final
V, which is nonnegative. Thus total divergence ≤ U E_alt N for the
number N of new answers. A fixed cap must be at least ceil(1.9/U).
The same reasoning bounds the **mean** below by 1.9/U without
integer rounding. This charges for earlier answers even if the next
query depends on them.

There are 1+6+36+216 = 259 edge strings per side. Global label reversal
leaves each probability unchanged, so only agreement across the cut
remains. Reversing the full list swaps the sides and preserves V.
This gives 259×260/2 × 2 contexts. Each has two alternative endpoints
and two tie endpoints. For each alternative endpoint take the worse
tie endpoint, giving 134,680 inequalities. The verifier checks them
with fractions, even when the solver only approximates optimal
weights. Validity needs no optimality claim.

### One budget for both signs, post hoc

The planned comparisons use 1.9 nats separately. A reviewer requiring
the **same rule** to achieve 80% power at both alternatives faces a
further constraint. Its probabilities of declaring + and − at the
common tie sum to at most .05. Thus the probability for + is at
most .0487 or that for − is at most .0013. In the corresponding
direction kl(.8,α)/U exceeds
2,300 for α equal to that cutoff, with the respective certified U
from [the table](README.md#checking-the-weights). Consequently a
common integer cap must allow at least **2,301** queries.

To check the strict inequalities, write 5 kl(.8,α) as the log of
(.8/α)⁴ / [5(1−α)]. Remove a power of two with exponent 13 or 34
respectively to leave a factor in [1,2]. For that factor and for 2,
bound log x below by twice the sum of yʲ/j for j = 1,3,5,7,9 with
y = (x−1)/(x+1). All omitted terms are nonnegative. The function
`common_cap` in [cost.py](cost.py) uses fractions for this check.

## Rate and finite precision

As t approaches zero, γ stays below one and b ≤ t/(1−γ). Every
conditional probability above is 1/2 + O(t²), so B = O(t⁴).
The query requirement grows at least as t⁻⁴ even with arbitrary
selection. At t = 0 all answer probabilities equal 1/2 for all
histories. No number of checks separates these laws.

The constructive rate matches in order. Let τ = t² and consider
0 < t ≤ 1/2. If all expanded radii are ≤ .001 τ, the report g
differs from truth by at most .002 τ and each status g has magnitude
≤ .003 τ. The report therefore wins. Its h differs from 1 by at most
3(.001 τ)². The errors in g+hρ and s₁−s₂ are at most .004 τ and
.002 τ. With |g| ≤ .252 τ and |g+hρ| ≤ .554 τ, the polynomial error
is below .005 (τ)². Its true magnitude is at least (τ)²/32. Taking
m = n ≥ 10⁸ t⁻⁴ suffices with exact roots or upward rounding of each
radius by at most .0001 τ. This coarse bound explains the rate only.
The fixed 10⁻¹² rounding in the actual replay meets that precision
condition for t ≥ 10⁻⁴. Arbitrarily close to zero a fixed rounding
step can prevent a decision forever.
