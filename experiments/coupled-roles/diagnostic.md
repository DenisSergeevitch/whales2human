# When an earlier role can test a model

T-4030 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Two checks answer different questions.** The original
[comparison](README.md) needs the later true role to distinguish
48% from 52% true changes in the two mechanisms with memory.
Checking the earlier role and keeping both recorded assignments
can instead reject a model with no such memory. It does so in both
mechanisms, even without verifying any gaps.

[Order of plans and results](diagnostic-plan.md) ·
[Exact reconstruction](linked.py) · [Power](conditional.py)

## A necessary check that does not require an inverse

Take the true role R at a retained start. Let X and Y be the
assignments at that start and the next retained start. We use X
and Y for **recorded** values throughout this supplement. Roles
and detection rates are as in [the main calculation](README.md#a-common-record).

Under the stationary first-order model of
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031),
given R, the next transition and its report are independent of
past reports including X. This holds even with reporting errors
that depend on both true endpoints of the transition. Sum over
any intervening missed starts. Thus

    a = Pr(Y=1 | R=0, X=0) = Pr(Y=1 | R=0, X=1) = b.

The same equality holds within the event that the next true start
is retained, since that event also belongs to the future given R.
These tests require both groups to have support, correct matches
and order, an accurate role check, eventual detection and unbiased
selection. Confirming adjacency must not add another selection
effect. A finite end of coverage that depends on the future can
invalidate the comparison. A failure could also reflect a third
role, changing conditions, annotation leakage or verification error.

In the two memory mechanisms in this PR the assigned role changes
with probability q=13/25 whatever the current true role. Write
r₀=4/5 and r₁=9/10 for retention by assignment. The next retained
assignment follows the recursions

    a = (1−q)(1−r₀)a + q [r₁+(1−r₁)b]
    b = q(1−r₀)a + (1−q) [r₁+(1−r₁)b].

In both mechanisms a=585/1069, b=549/1069. With verified true
neighbors, weight each row of the transition by retention and
normalize within that row. Now a=39/71 and b=27/53. The positive
differences 36/1069 and 150/3763 contradict the necessary equality.
They do not separate the two memory mechanisms from each other.

## A failed prediction

At p=q=13/25 the probability that the preceding assignment differs
from the current one is q conditional on **each** joint state.
The forward probability is also q. Given the joint state, past
and future are independent. Recursively the assignment history
adds no information about the present true role beyond the current
assignment, even after detection selection based on that history.
I expected this to make a one-role check in context uninformative.
The fitted memoryless explanation need not have this property.

To see the distinction, define G as the retained pair table, A as
the joint pair and true-adjacency table and H_y as the first and
third mark table with middle mark y. U is the joint table of current
mark and current true role. Use full population probabilities.
The two-state model of
[#4051](https://github.com/DenisSergeevitch/whales2human/pull/4051)
with these nonsingular G and U must give

    Z = U⁻¹ A G⁻¹ U
    M_y = U⁻¹ H_y G⁻¹ U
    F = I − Z,   D_y = Z M_y.

Here F describes a missed step, D_y a recorded step, and M_y the
next retained observation. These are valid nonnegative kernels
with stochastic total F + Σ D_y. In fact if E has rows (.95,.05)
and (.05,.95), replacing each assigned-state kernel T by E⁻¹ T E
gives this reconstruction. The factors cancel in word probabilities,
including those that specify missing positions, with the initial
row multiplied by E and E times the ones column unchanged. The
calibration table U agrees too. But the probability of recorded
x,y with true i,j now has to equal U[x,i] M_y[i,j], or
U[x,i] D_y[i,j] jointly with adjacency. Compare after summing out
one role. Total variation distance from the memory model at p=q is

| Population | Keep first role | Keep later role | Keep both |
| --- | ---: | ---: | ---: |
| Retained pairs | 19/5345 | 0 | 21527/5037100 |
| Condition on adjacency | 5491/1300320 | 0 | 289/57792 |

## What the comparison can cost

Fix R=0, a>b as the alternative, one sampling frame and n.
From two independent streams, one for each initial assignment,
take the first eligible start with verified R=0, then repeat
with fresh independent units. No shared episodes or overlapping
windows. Neither group is recruited by Y. Among pairs with
different Y values, (1,0) has probability

    θ = a(1−b) / [a(1−b)+(1−a)b].

Under equality, the independent discordant signs are fair.
Stop at n discordances and reject for at least k positive signs.
Abstain on uncertain verification or if enrollment falls short.
The first sizes passing 80% on the planned grid are

| Frame | θ | n | k | Null tail | Power |
| --- | ---: | ---: | ---: | ---: | ---: |
| Successive records | 8450/15831 | 2048 | 1062 | .04872 | .91945 |
| True neighbors | 169/313 | 1024 | 539 | .04881 | .81665 |

The first frame at n=1024 has power .69365. These are alternative
designs. Trying both and reporting the better result would lose
the stated risk control. They are not minimum sample sizes.

Even the first scheme needs an expected 4,106.5 matched pairs.
Each requires 1/.95 + 1/.05 role inspections on average. This
means about 86,453 inspections for this sampling rule. The second
scheme averages 43,196 inspections **after** confirming adjacency.
If each candidate's adjacency costs another check before role
selection, divide the expected role checks in each stream by
its probability of adjacency, (1−q)r₀+q r₁ or q r₀+(1−q)r₁.
This adds about 50,819 gap checks. No proposed field sample or
lower bound on the cost of other designs follows.

## Replay

From the repository root with Python 3.12, standard library only.

    python3 -IB experiments/coupled-roles/linked.py
    python3 -IB experiments/coupled-roles/conditional.py

The first script compares every cell in rational arithmetic.
The second computes integer binomial tails and checks an independent
recurrence centered at the mode. Another Codex agent reconstructed
the conditional tables from the two mechanisms and the fitted
alternative, and recovered the cutoffs, powers and costs. No field
recordings or identity information enter these calculations.
