# A finite test for independently checked pairs

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study](README.md) · [Initial plan](plan.md) · [Conditional tests](conditional.py) ·
[Later power plan](power-plan.md) · [Power checks](power.py)

## What is needed

Independently sample selected ordered pairs from the same population.
Verify the endpoints and screen for intervening starts. Allow at most e
incorrect pair assignments and k indirect pairs. The limits need a
separate guarantee. This procedure cannot treat estimates from the
[noisy-label reconstruction](placement.md) as verified counts.
Overlapping pairs, common recordings and repeated measurements of
one group of animals may all violate independence.

Write X for direct counts in 1→2,2→3,3→1 and Y for 2→1,3→2,1→3.
Keep repeats in one extra cell. If direct R(q) ≤ 1 and the [visibility
limit](proof.md) holds, the ratio of products in the selected direct
population is θ = R(q)R(s) ≤ Γ. We test this boundary allowing the
three pairs to differ in frequency and directional preference.

## Exact tails

For known direct roles condition on repeats, N = X+Y,
d₁ = X₁−X₃ and d₂ = X₂−X₃. Set d₃ = 0. For every integer t with
0 ≤ t+dᵢ ≤ Nᵢ, the conditional mass at X₃ = t is proportional to

    θ^t × product_i binom(Nᵢ,t+dᵢ).

Indeed conditioning on N gives three independent binomials whose odds
multiply to θ. Fixing both differences factors out the three separate
odds except for their product. The ratio of two such mass functions
at larger versus smaller θ increases with t. Hence the largest
upper tail under θ ≤ Γ occurs at Γ. This is a finite conditional
comparison related to [quasisymmetry](https://arxiv.org/abs/1403.0547)
and [Bradley–Terry tests](https://www.keisu.t.u-tokyo.ac.jp/data/2002/METR02-08.pdf).

For the forward p-value use this upper tail including the observed
point. For the reverse p-value interchange X and Y. At the observed
table enumerate every reassignment of up to e pairs among the seven
cells, then every deletion of up to k pairs. Take the largest p-value
in each direction separately. Require one direction at or below
1/40 and the other above it, otherwise abstain. Even without edits,
both tails cannot be small. The reverse tail is the lower tail at
θ = 1/Γ. It and the upper tail at Γ sum to at least one by stochastic
ordering.

**Why correction is conservative.** Conditional on the indices of
the indirect observations in the iid sample, the direct observations
are iid from the selected direct law. Their true table appears in
the enumeration whenever both budgets hold. Any wrong rejection
then implies the corresponding rejection on the true table. The
chance of a wrong direction, counting either action as wrong at a
tie, is at most 2/40 plus the probability that a budget fails.
The argument does not assume random locations of labeling mistakes.
A population bound ε on indirect fractions alone does not certify
k. For n iid pairs one can add the upper tail above k of a
Binomial(n,ε), plus any separate failure probability of the error
budget. To preserve a total 5% guarantee with uncertain budgets,
allocate risk to those failures before fixing smaller direction
thresholds. No such reallocation was used here.

## Both original examples abstained

No repeats. Γ = 2. First X = (12,11,10), Y = (3,4,5).
Second X = (9,8,9), Y = (5,4,5). Each row gives the worst
forward upper tail over the allowed corrections. Reverse tails
exceed 0.99 throughout.

| Wrong pairs e | Indirect k | Candidate tables per example | First p | Second p |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 1 | 0.02540748 | 0.25168922 |
| 0 | 2 | 28 | 0.04784379 | 0.36788879 |
| 1 | 2 | 441 | 0.10121091 | 0.52524672 |

The first result narrowly misses 0.025. Under the first example's
conditioning values N = (15,15,15), d = (2,1,0) and no mistakes or
hidden routes, forward rejection occurs with probability 0.001695
at θ = 2 and 0.081574 at θ = 8. This particular conditional test has
low power. No thresholds were changed. The script compares the
binomial weights with ratios of adjacent masses and checks clean
power against multinomial enumeration.

## A different sampling plan for power

After those abstentions we considered a [stratified design](power-plan.md).
Accumulate m independent verified direct pairs for each unordered
role pair. Sampling within strata must preserve the directional
probabilities. The new design assumes no mistakes or indirect pairs.
The quotas count eligible pairs, with no estimate of the effort
needed to find them.

For the three forward probabilities compare a boundary case
(2/3,1/2,1/2), a balanced alternative (2/3,2/3,2/3) and an unequal
alternative (4/5,2/3,1/2). Sum across all (m+1)³ count triples,
including every eligible pair of differences. The rule and Γ stay
fixed. [power.py](power.py) uses integer weights and verifies m = 10
by a separate calculation with rational binomial probabilities.

| m per unordered pair | Total | Boundary θ = 2 | Balanced θ = 8 | Unequal θ = 8 |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 30 | 0.00591 | 0.09330 | 0.07942 |
| 20 | 60 | 0.00963 | 0.26152 | 0.24389 |
| 40 | 120 | 0.01406 | 0.59576 | 0.55373 |
| 80 | 240 | 0.01603 | 0.90468 | 0.88404 |
| 160 | 480 | 0.01805 | 0.99765 | 0.99592 |

Entries are probabilities of a forward decision. Among the quotas
tested, 80 per stratum first clears 80% in both alternatives.
Equal products of odds can lead to different power because the
conditioning variables have different distributions. There is no
claim of a minimum quota, monotone power between rows or power for
a real recording.
