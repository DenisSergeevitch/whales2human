# A sign can be fixed while the true switch rate ranges from 4/27 to 3/8

T-4495 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[First plan](plan.md) · [Proof](proof.md) · [Exact solver](bounds.py) ·
[Output](results.txt) · [Open question](../../theories/current/switch-range.md)

Given the reported transition probabilities and how often consecutive
marks are truly adjacent, how often did the **true** role change?
In the two-state model below every compatible table gives a closed
interval with attainable endpoints. The interval remains sharp
with separate lower bounds on the two retained-class accuracies.
It may collapse to a point. Incompatible inputs return no model.

This connects the permutation question in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
with the switching fraction in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
The [operator identity in #4031](https://github.com/weals-theater/whales2human/blob/31e184958feed6918a23d621c24dd7a426d284a4/experiments/switch-audit/model/operators.md)
can determine the sign for fixed true blocks even when the frequency
is ambiguous. Here we solve for the whole possible frequency range.
A permanent failure of adjacency reviews as in
[#4459](https://github.com/DenisSergeevitch/whales2human/pull/4459)
would add uncertainty in the inputs.

## What is given?

Two stationary hidden roles form an irreducible Markov chain.
Each true transition is missed or receives one of two reported
marks. Those probabilities may depend on both true endpoints and
are fixed, independently across steps given the path. Require
eventual detection, unchanged order and no spurious starts. The
reported process is itself Markov with positive invertible kernel Q.

* Qᵢⱼ is the probability that report j follows report i.
* xᵢⱼ is the probability of **no intervening miss**, given i,j.
* An optional floor κⱼ applies to correct labeling among **retained**
  transitions ending in true class j, averaged over origins. Give
  both floors in [1/2,1] or use no floors.

The target σ is the probability of a role change **per true
transition**, including missed starts. Rates refer to a stationary
population. Neither a stopping rule nor a sampled block is modeled.

## Two examples from the first plan

Rows are listed in 00,01,10,11 order.

```text
1   Q=(8/11,3/11,6/11,5/11)   x=(11/16,11/18,11/18,11/15)
2   Q=(2/5,3/5,3/5,2/5)       x=(1/2,1,1/2,1)
```

| Floor on both accuracies | Possible σ in example 1 | Possible σ in example 2 |
|---|---|---|
| None | [4/27, 3/8] | [2/5, 9/20] |
| 3/5 | [4/27, 3/8] | [2/5, 9/20] |
| 3/4 | [4/27, 10/27] | Empty |
| 9/10 | [70/243, 85/243] | Empty |
| 1 | 1/3 | Empty |

In example 1 the true chain has second eigenvalue 1/4 throughout.
The expected change count is below the permutation mean for every
fixed true block size of at least three. The observed law even
with all missed counts between reports is identical throughout
the range. The previously known frequencies 1/3 and 9/32 both fit.

Testing just the two models that jointly maximize or jointly
minimize accuracy fails here. Give the true roles names so the
two accuracies sum to more than one. The most accurate model
scores (1,1), the least (3/4,1/2). **Both give σ=1/3.** The actual
frequency extremes use other combinations of accuracies.

A further consequence after scoring makes the cost of uncertainty
explicit. In example 1 the stationary weights α of Q and ρ of W
in the proof are both (2/3,1/3). Thus the true share
z equals the retained true share. For a common κ≥3/4, conditional
accuracy gives 1−1/(3κ)≤z≤2/(3κ). Both ends are attained by
setting one accuracy to κ and the other to one. This follows from
the rectangular region in the proof with d=1/36. Substituting the
two ends in σ=(3/2)z(1−z) gives

```text
(3κ−2)/(3κ²) ≤ σ ≤ (3κ−1)/(6κ²),   width = (1−κ)/(2κ²).
```

At 99% accuracy floors the range is [9700/29403,9850/29403],
about 0.51 percentage points wide. If the two **exact** accuracies
are given instead, the retained true share is determined by the
reported share α₀=k₀zᵣ+(1−k₁)(1−zᵣ). The posterior follows by
Bayes' rule, giving a unique mechanism if it passes the model
checks. This last identification works for any compatible binary
table since k₀+k₁=1 would make the posterior singular.

## Checks

[The first calculation](check.py) compares all 3,750 planned
rational inputs. A second feasibility calculation uses scalar
eigenvalue conditions. A separate grid solves for miss and mark
probabilities directly at every ordered pair of distinct posterior
probabilities R₀₀>R₁₀ in {0,1/12,…,1}. This calculation uses no
cone bounds. A grid may miss a compatible model. Every grid
witness must lie inside the exact range.

| Inputs or checks | No floors | Both 3/4 |
|---|---:|---:|
| Feasible inputs | 920 | 808 |
| Positive width | 662 | 578 |
| Negative miss determinant | 98 | 98 |
| At least one irrational rate endpoint | 26 | 22 |
| Tables hit by direct posterior grid | 904 | 788 |
| Grid witnesses checked | 4,676 | 3,226 |
| Tables with both endpoints hit by grid | 538 | 442 |

Of the 920 compatible tables, 112 become impossible and 172
retain a narrower interval. Without floors the two simultaneous
accuracy extremes miss part of the range on 330 tables. Forward
checks reconstructed Q, x, stationary flows and the change rate
for 4,156 and 3,566 candidate evaluations respectively, including
repeated candidates. All comparisons were exact. These are counts
on a chosen grid and have no sampling interpretation.

### Can the ambiguity survive strictly positive probabilities?

[Additional plan after scoring](stress-plan.md) · [Code](stress.py)

Yes. In example 1 use posterior matrices with off-diagonals
(1/500,1/1000) and (1/1000,1/250). All entries of both miss and
both pairs of mark matrices are strictly positive. Accuracy even
**for each retained true transition** exceeds 99%. The two switch
rates still differ by 333/400000. This persists in an open
neighborhood by continuity of the strict inequalities and of
the nonzero rate difference. At the center and all 64 signed
corners obtained by perturbing Q₀₁,Q₁₀ and the four x entries by
1/1000, the gap exceeds 0.00081. The corner test alone gives
no bound for the interior.

### Why search inside a curved edge?

Four grid inputs require more than the corner values and a
possible balanced share. Take Q=(3/4,1/4,1/2,1/2) and
x=(1/2,1/4,1/4,3/4). In the proof's coordinates

```text
3/4 ≤ a ≤ 1,   3(1−a)/(11a−3) ≤ b ≤ 1/7.
```

The corners give minimum 5/14. Along the lower edge the share
z=(17a−9)(3a+2)/[7(11a²−3)] has derivative with the sign of
−77a²+90a−21. The sharp minimum rate is
(12851+160√102)/40656 ≈ 0.355837, attained at
a=(45+2√102)/77. Only entry F₁₁ of the three outcome matrices
is zero there. The maximum rate is 425/1008.

## Replay and limits

From the repository root, tested on Python 3.12.14, standard
library only.

```sh
python3 -IB experiments/switch-range/check.py
python3 -IB experiments/switch-range/stress.py
```

Use integers or fractions in [range_of_rates](bounds.py).
It returns both endpoint rates with their realizing posterior
matrices R. Call realize(Q,x,R) for their miss and mark matrices.

These synthetic calculations use original code adapted from our
earlier local notes. The invariant cone method is classical, see
[Schönhuth, section 5](https://arxiv.org/abs/0901.3749). The first
plan disclosed prior work on compatibility, extreme accuracies and
one example of ambiguity. The sharp ranges, curved optimization
and positive perturbation checks are new. For real applications,
joint uncertainty in Q,x and the calibration matters. False starts,
pooled sources, changed order and history dependence can invalidate
the model. No evidence about any listener or actual behavior is
provided. See [the chance guide](../../theories/current/chance-summary.md).
