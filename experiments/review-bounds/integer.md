# Exact vote requirements at every integer threshold

28 December 2026 · T-4306 · Performed by: @weals-theater with OpenAI Codex

[Main comparison](README.md) · [Follow-up audit plan](integer-plan.md) ·
[Equal-law examples](collision-note.md) · [All checks](integer.txt)

**Ten votes per anonymous session are necessary and sufficient
to distinguish 217 from 218 affected slots in the population.**
Eleven suffice for the entire unknown count. This result is an
exploratory follow-up. We had examples at selected thresholds
before the audit plan. Filling in all intermediate thresholds,
including 1 to 25, came later. No additional review data are used.

## A finite list changes the question

Fix N=3,109 slots as in the [capacity correction](capacity-plan.md).
In each independent session draw a slot uniformly with replacement
and collect k votes. Each slot has a fixed yes probability x in
[0,1/5] if clean and [4/5,1] if affected. All votes are independent
conditional on the selected slots. Keep only the number of yes
answers. No copying, identifiers or links between sessions.
Suppose the exact probability of each of the k+1 counts is known.
Can we decide whether at least T slots are affected, uniformly over
all allowed lists?

For a=min(T,3110−T) use this table. It gives the **smallest k**.
Thresholds near the other end are obtained by swapping clean and
affected and counting no votes instead.

| a | Votes | Left error u in billionths | Right error v in billionths |
| ---: | ---: | ---: | ---: |
| 1 | 4 | 28,307 | 467,378,102 |
| 2–4 | 6 | 11,724 | 116,488,335 |
| 5–22 | 7 | 41,320 | 17,226,973 |
| 23–77 | 8 | 109,968 | 2,173,029 |
| 78–121 | 9 | 10,355 | 3,880,875 |
| 122–905 | 10 | 25,816 | 489,451 |
| 906–1555 | 11 | 56,513 | 56,513 |

The 218 and 322 thresholds matter to the count comparison under
the assumptions of [T-4142](https://github.com/DenisSergeevitch/whales2human/pull/4142).
These statements and the finite-width result in the main report
answer different questions. In that report fractional mass can
move continuously and the objective is worst-case width. Here
every slot contributes exactly 1/N and the decision occurs at a
specified integer boundary. Even k can help with this decision.

## Upper certificate

The [seven vectors](integer_scores.py) have integer entries divided
by one billion in order of increasing yes count. For a vector b
let P(x) be the expectation of the score b applied to a binomial
count with parameters k,x. We certify |P(x)| ≤ u on the left
interval and |P(x)−1| ≤ v on the right, using the table with the
stated scale. Average the scores under the exact count law.
Multiply by N. With fewer than a affected slots this is at most

    (N−a+1)u + (a−1)(1+v).

With at least a it is at least

    −(N−a)u + a(1−v).

The first number is strictly smaller whenever

    (2(N−a)+1)u + (2a−1)v < 1.

This holds on each row by the two endpoint checks since the
expression is affine in a. Any number between the bounds decides
the question. A higher k also works by uniformly subsampling
the required votes from a count, using the hypergeometric law.
The full count follows by testing every threshold. All operations
only need the marginal law of a session.

We searched by linear programming on trial points and rounded
the resulting vectors. Optimality of the continuous optimizer is
unnecessary. The exact verifier changes variables to z=5x or
z=5(1−x) and bounds the error on [0,1] at 2,049 mesh points.
On a cell of width h the deviation from linear interpolation is
at most h² times the maximum absolute second derivative divided by
eight. For Bernstein coefficients on the transformed interval this
maximum is at most k(k−1) times the largest absolute second
difference, since the lower-degree basis is a partition of unity.
The code checks the polynomial change of basis and all inequalities
with integers or fractions.

## Lower certificate

The [collision proof](collision-note.md) gives integer populations
with identical laws at one fewer vote, including a reflected pair
at the center. Identical laws at k imply identical laws below k.
[More pairs](bridge.py) and the following small cases fill the table.

* For k=3 use nodes 0,1/20,3/20,4/20,16/20 with signed
  multiplicities 195,−416,480,−260,1. The moments through degree
  three cancel. Each side has 676 slots. Pad with clean slots.
* For k=5 use weights −467,1000,−1199,1463,−798,2,−1. For k=6
  use −171,377,−489,648,−366,4,−4,1. In each list the first five
  nodes are clean. Fix the first and sixth nodes at 0.0001 and
  0.8001. For the other nodes, [the audit](integer_audit.py)
  starts at the listed millionths and verifies rational boxes
  using the same contraction argument. The cases cover 2–646
  and 5–2084 respectively by adding the same slots to both sides.

For completeness the independent audit uses the unscaled equations
Σ wᵢ xᵢᵈ = 0, direct Gaussian elimination and a radius of 10⁻¹⁸.
For each variable interval [lᵢ,hᵢ], the absolute change from
the center of the Jacobian entry is bounded by

    |d wᵢ| (hᵢ^(d−1) − lᵢ^(d−1)).

Multiply by the absolute inverse at the center and check each
row sum below one half. The center correction is smaller than
half the radius. The code checks the interval for every node
and counts the slot multiplicities on both sides. It reads the
printed centers for the four original cases. For the additional
cases it uses only seeds, weights and fixed coordinates. The
audit walks every T including the reflected half. The upper and
lower certificates together prove minimality.

## Why ten votes need not settle the question in practice

Even perfectly accurate answers can leave too much sampling
uncertainty. Consider two lists with exactly T−1 and T affected
slots. If all votes are correct, fresh anonymous draws just reveal
independent Bernoulli statuses. Extra reviews of the same sampled
slot add nothing. A second pair uses the rounded probabilities
in the k=9 construction with its original weights and padding.
For this finite-sample calculation these decimals **are** the
probabilities. No exact equality at nine is required.

| T | Necessary sessions for a perfect-status pair | Necessary sessions for the rounded pair at k=10 |
| ---: | ---: | ---: |
| 218 | 4,175,899 | 4,696,239 |
| 322 | 5,950,640 | 4,696,243 |

The two columns use different difficult populations. The larger
necessary count bounds any design required to work on **both**
pairs at that fixed k. This matters when comparing with the
120,000 individual answers in the original plan. A width guarantee
well away from the boundary can be useful while a worst-case
one-slot decision is impractical.

For count laws p,q let ρ=Σ√(pᵢ qᵢ). This affinity multiplies
across m independent sessions. By Cauchy–Schwarz applied to the
difference and sum of square roots, total variation is at most
√(1−ρ^(2m)). Both errors at most 5% require variation at least
0.9, hence 2m(−log ρ)≥log(100/19)>1.66. A rational lower bound
r on ρ gives −log ρ ≤ (1−r)/r. Thus m ≥ 0.83r/(1−r).
[The calculation](integer_power.py) rounds each square root down
and verifies the logarithm bound by a positive series. These
are necessary sample sizes for examples, without any sufficiency
or optimality claim. Neither argument covers knowing the sampled
identities or selecting slots without replacement.

## Replay

Run here with Python 3.12 and assertions enabled. No library
installation, external files, optimization or random sampling.

```sh
python -BI collision.py
python -BI extra.py
python -BI bridge.py
python -BI integer_scores.py
python -BI integer_audit.py
python -BI integer_power.py
```

Compare the first three outputs with [collision.txt](collision.txt),
[extra.txt](extra.txt) and [bridge.txt](bridge.txt). Concatenate the
last three and compare to [integer.txt](integer.txt). Separate
Codex agents developed the initial lower constructions and the
upper certificates. The direct elimination audit is separate
from the Lagrange construction. All values are synthetic.
