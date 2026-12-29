# Which true favorable answers appear on the proposed tickets?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**82 pair comparisons suffice** for the conditional 5% procedure
at M=144 with free ends, if every draw passes. This is a retrospective
design calculation. No recorded role was verified. The failed
initial prediction and the earlier result of 138 pair draws or
101 combined draws remain results of their respective rules.
Those earlier optima apply to the bound counting *all* true
favorable answers. Some of them cannot appear on the proposed tickets.

The [first exclusion](extension2-plan.md), [pair refinement](pair-plan.md)
and [replay](replay-plan.md) were developed after looking at previous
design costs. Keep r=.47, u=(1+r)²/2 and J from the
[discrete calculation](README.md). In a block of n retained starts
write D and S for the proposed and true numbers of changes and a
and b for their minority counts. Write h(b)=2b(n−b)/n and
C=(n−1)(n−2)/n. The two procedures below use exactly the same forms
of tickets as before. Each block uses one scheme.

## The risk bound

For a fixed truth let P be the weight of the actually passing tickets
in this block. It is enough to bound P−S+J(b) by H_block. Indeed
the completed excess obeys E_block ≥ S−J(b)−u m for m misses.
Consequently E≤0 with at most M misses implies that the passing
weight over all blocks is at most H = u M + Σ H_block. If F is
the proposed weight, sampling independently with replacement gives
probability at most (H/F)^k that all k draws pass. This uses fixed
truths, perfect verification and one design frozen before any draw.
A failure or uncertainty precludes certification. No independence
of the proposed role errors, adjacent tickets or recording days
is needed. No claim follows about missed starts outside the
specified blocks or the population.

## A bound from counts

For the pair scheme take t=0,.1,…,1 and α=2t/n. Use weight 1−α
on proposed differences between neighbors, and α on equal proposed
roles at non-neighbors. Singletons have no pairs. Counting all
favorable answers in the truth would give S+t[C−h(b)]. Two sets
of favorable answers are provably absent from the ticket pool.

* If D=0 and b>0, at least one true change cannot be a ticket.
  Subtract 1−α in that case.
* Label each list's minority one, choosing either orientation on
  ties. Let x count positions where both lists say one. The number
  of true equalities across opposite proposed marks among all pairs
  is x(b−x)+(a−x)(n−a−b+x). The function is concave in x between
  zero and min(a,b). Because a,b≤n/2 its smaller endpoint value
  is L=(a−b)(n−a) if b≤a, or L=(b−a)a otherwise. At most D of
  those pairs can be neighbors. Subtract α max(0,L−D) for
  missing non-neighbor equalities. These are disjoint from the
  first exclusion.

Thus with B(b) the sum of those two deductions use

```text
H_block = max_b [J(b) + t(C−h(b)) − B(b)]
F_block = D + t(C−h(a)).
```

For the role scheme, give proposed neighboring differences unit
weight and proposed majority positions weight v. On a tie use zero
as the proposed majority. At most n−b true positions can have this
role. The first deduction still applies with t=0. Therefore use

```text
H_block = max_b [J(b) + v(n−b) − 1{D=0 and b>0}]
F_block = D + v(n−a).
```

Use v=0, 2 and the intermediate slopes of the upper concave hull
of (b,J(b)−1{D=0 and b>0}). Single-role tickets are available only
if external evidence can establish the actual local role.

## A sharp passing-weight calculation for the pairs

For each t and b maximize P−S directly. Every change of orientation
of an entire binary list leaves pair comparisons unchanged. Thus
each list can have its minority labeled one. In a prefix retain
the last true bit, the number of true ones and the number of joint
ones. On each step write d and s for the proposed and true change
indicators. Accumulate

```text
(1−α) d s − s − α (1−d)(1−s).
```

The first term counts passing neighboring differences. The second
subtracts the true changes. The last removes neighboring pairs that
will otherwise be counted as equal in both lists. At the end add

```text
α Σ c(c−1)/2     over c = x, a−x, b−x, n−a−b+x.
```

These four cells count all pairs equal in both lists. The result
is P−S. For fixed state future contributions are identical, so
retaining the largest prefix value is exact. Multiply by 10n to
use integers. Maximize over final states with b true ones, add
J(b), then maximize over b. This tightens H_block while leaving
F_block unchanged. The word “sharp” applies to P−S at fixed b.
Neither the joint risk bound nor the number of draws is claimed
optimal. The role scheme is unchanged.

## One prospective choice

Choose the smallest H_block−.97 F_block in each block. This number
.97 is a fixed design parameter, independent of all audit outcomes.
Compute the final risk from the resulting H/F. The table shows
distinct designs on the same roster. Pick one before sampling.

| Passing bound | Allowed scheme | Draws | Risk at one fewer | Risk at this count | Expected role draws | Expected endpoints |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Counts | Pairs only | 92 | .050595 | .048963 | 0 | 184.00 |
| Counts | Roles and neighboring differences | 99 | .051223 | .049693 | 45.00 | 153.00 |
| Counts | Choose by block | 88 | .050465 | .048762 | 7.90 | 168.10 |
| Sharp pairs | Pairs only | 82 | .051506 | .049654 | 0 | 164.00 |
| Sharp pairs | Choose by block | 82 | .051450 | .049600 | .19 | 163.81 |

A role draw asks for one endpoint. A pair asks for two endpoints
and requires the binary relation between their roles. Counts
include repeats and give no measure of fieldwork time. The
pair-only 82 avoids every separate role query. Fewer endpoint
requests are possible if role verification is available.

## Replay and sampling

Use the original CSV and selection in [the plan](plan.md).
[The script](supported.py) uses the standard library and local
`audit.py` and `refine.py`. From the repository root run

```sh
python3 -I -B experiments/role-budget/supported.py S19A.csv
```

The checks cover 85,676 combinations of proposal, truth and weight
through length six. They count actual passing tickets, test the
inequality and match each sharp value separately by true minority
count. For all six full-panel variants they check the proposed
mass in every block and compare risks with exact fractions.

To use one prospective design from this directory, first freeze
the roster, M and choice of method. The code below illustrates
a separate draw. No such draw enters the reported calculations.

```python
from pathlib import Path
import audit, supported

blocks = [w for group in audit.load(Path("S19A.csv")).values() for w in group]
choice = supported.fit(blocks, bound="sharp", method="pair")
draws = audit.sample(supported.tickets(blocks, choice), audit.cost(choice.ratio))
```

The alternative count rule takes `bound="counts"`. Use `method="role"`
for the role scheme alone or `method="combined"` for a choice by block.
Never retry or choose among procedures after seeing outcomes.
