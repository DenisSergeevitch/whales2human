# What changes when a missed start can join two episodes?

T-4238 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Allowing the ten-second rule to run again after each correction lowers
the first possible sign failure from 211 missed starts to **195**.
With 28 listed entries also allowed to be wrong or spurious it drops
from 135 to **117**. The first reduction is smaller than predicted.
The second changes what a fixed-partition guarantee would protect.

[First plan](plan.md) · [Joint calculation planned after pure omissions](mixed-plan.md) ·
[How the proof works](proof.md) · [Separate implementation and mixed tests](independent/README.md) ·
[Short interpretation](../../theories/current/rebuild-runs.md)

## Two ways a boundary matters

In each corrected block count adjacent changes of binary annotation
role and subtract 2ab/(a+b), the mean number after shuffling its a
zeros and b ones. Add over blocks. Take two artificial blocks 0000
and 1111. Each scores zero. Put one missing start between them to
connect them, copying either endpoint. Now there is one switch but
the reference is 40/9. Even if no label changed, pooling the counts
changed the reference.

Conversely, an apparent shortcut can be illusory. If two same-role
endpoints are 31 seconds apart, a join needs at least three new
starts. Putting the other role among those three adds at least two
switches. Paying only for the number of additions and freely
balancing the counts can produce an impossible minimum.

## First possible nonpositive sum

Each row minimizes the sum over all permitted corrections. The
previous column is the score with one fewer omission permitted.
Budgets are ceilings. The two data panels overlap.

| Previously used panel | Wrong or spurious rows allowed | Fixed blocks in [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142) | Rebuilt blocks | Previous | At failure | Joins / required starts in a witness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 14 dates, 2,888 rows | 0 | 211 | 195 | +0.150340 | −0.856965 | 20 / 21 |
| Same | 28 | 135 | 117 | +0.962816 | −0.119637 | 20 / 21 |
| Largest date out, 1,622 rows | 0 | 120 | 115 | +0.960040 | −0.039960 | 6 / 6 |
| Same | 16 | 77 | 73 | +0.810215 | −0.248608 | 6 / 6 |

The [predicted](plan.md) joint 10% reduction under pure omissions
failed on both panels. Those reductions were 7.6% and 4.2%.
Pure omissions allowing **at most one join in the entire panel**
need 208 and 119. A single suspicious boundary, such as the timing
case in [#4234](https://github.com/DenisSergeevitch/whales2human/pull/4234),
cannot alone account for the difference between the columns.

For comparison, when we charge every joined gap just one start,
even if it takes several to span the time, the thresholds become
190 and 115. Requiring at most one start **inside each joined gap**
and respecting actual gap lengths gives 195 and 115. In this last
test other positions can still hold multiple starts. Relaxing the
role cost in compulsory bridges gives 178 and 113. That shortcut
loses 17 starts of protection on the full panel. It supplies a
lower bound on the score, with no witness required. Independent
minimizers for this artificial relaxation selected different joins
at a tied score. We make no claim of a unique correction.

## What about false rows?

Reinserting a deleted row can heal a break. The fixed-partition
argument that simply copies a neighbour may fail. Restoring its
listed role can raise the score by at most two, even across a break.
A flip can lower it by less than four. Applying four to all bad
rows gives only 92 and 55 guaranteed omissions at 28 and 16 bad
rows. We then used a [tighter test](independent/README.md).

Let F(e,m) be the lowest score with up to e flips and m omissions,
recomputing the groups. If d of E bad rows are actual deletions,
the score is at least F(E−d,m)−2d. We evaluated every d. The
smallest bound at all four adjacent mixed-budget scores occurs at
d = 0. Thus the flip-only thresholds really are sharp for the
larger error class here. At 117 and 73 omissions, requiring even
one genuine deletion leaves a lower bound above +0.7424 and
+0.3069 respectively. A replacement at exactly the old time can
be retained or charged as a flip. This distinction matters to the
last statement.

## Scope and replay

Credit the Dominica Sperm Whale Project and Assayag, Gero, Paradise
and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment).
Use the original CSV matching the hash in [the plan](plan.md).
The first view in each register date supplies one ordered list of
retained starts. Ties, unscored roles and recording changes stay hard
breaks. Within those limits the model permits arbitrarily close
insertions, hidden-only blocks and extension beyond each run. It does
not correct a tag clock, establish a physiological rate, substitute
one recording for another or infer the true role of any row. The
[known faults](../../tools/known-faults.csv) and [second-view
coverage](https://github.com/DenisSergeevitch/whales2human/pull/4224)
preclude treating the model as a verified description of omissions.

Run in the project root with Python 3.12.14 and NumPy 2.3.5. Set csv
to the external file. No download, seeds or saved paths are needed.

```sh
python3 -IB experiments/rebuild-runs/repair.py "$csv" tools/encounters.csv
python3 -IB experiments/rebuild-runs/small.py
python3 -IB experiments/rebuild-runs/independent "$csv" tools/encounters.csv
```

Compare [suffix recursion](repair.txt), [6,576 local tasks](small.txt)
and [prefix recursion, flips and deletion bounds](independent/verified.txt).
The two analyses were implemented separately with OpenAI Codex. Both
use the same observations. These are exploratory sensitivity calculations
and checks on artificial cases. They give no estimate of the prevalence
of errors. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
concerns a stationary population. A positive corrected list score here
does not identify the population sign, the number of callers or a
response by another whale.
