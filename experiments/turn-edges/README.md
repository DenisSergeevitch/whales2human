# Which comparisons survive pooling the two turn directions?

28 December 2026 · [T-4402](https://github.com/DenisSergeevitch/whales2human/pull/4402)
· Performed by: @weals-theater with OpenAI Codex

**Only the two end comparisons of each chain remain in the pooled
difference.** Chain lengths alone fix how much cancels. On the main
selection, 170 of 348 appearances cancel (**48.85%**). This misses
the planned majority threshold before we look at any click counts.

For the separate interior comparison we kept the selected chains
of five or more calls fixed and used exact matches. Even reassigning
every count freely within its recorded role and chain could not give
a two-sided date-reversal tail below **1/2**.

[Initial plan](plan.md) · [Support plan](support-plan.md) ·
[Matrix plan](matrix-plan.md) · [Proofs](proof.md) ·
[Complete results](results.txt) · [Method note](../../theories/current/turn-edges.md)

## A pooled comparison

At the end of the middle call in B,A,B, is its click count closer
to the following or the preceding B, using exact matches? Also score
A,B,A. These are binary **recorded roles**, W for a mark attributed
to the wearer and O for another mark. O may combine multiple callers.
We condition on all three observations, including the next start
within five seconds. The roles do not identify a listener.

In any alternating chain, score each center by the match after it
minus the match before it. Every shared comparison enters once each
way. Thus the sum is the last edge's match minus the first edge's
match, no matter what happened in between. This applies to this
particular equal-weight contrast. It makes no such assertion about
the fitted or role-specific forecasts in [earlier work](plan.md#before-calculating).
The earlier studies supply comparisons and selection rules. The pooled
contrast here is new. It does not revise their results.

A chain with L ≥ 3 calls contributes L−2 centers and L−3 shared
edges. With C centers across K such chains, 2(C−K) appearances
cancel out of 2C. The fraction exceeds half exactly when C > 2K,
equivalently when the mean length of these chains exceeds four.
This describes chain construction under the eligibility rules.
It says nothing about a whale's choice of click count.

| Main sample | Count |
| --- | ---: |
| Rows on 14 reused dates | 3,933 |
| Other tag that day | 748 |
| Two days with clock faults | 310 |
| Disputed W assignments in [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389) | 25 |
| Split or double credit | 47 |
| Role label, invalid row or tied time | 157 + 46 + 14 |
| Remaining calls | 2,586 |
| Chains including singletons / adjacent edges | 1,993 / 593 |
| Chains with at least three calls / scored centers | 89 / 174 |
| Matches after / before | 101 / 94 |
| Net centered on O / centered on W | +2 / +5 |
| Net from end edges alone | +7 |

Exclusions are counted once. Rejected positions interrupt chains.
See the [selection and pause rules](plan.md#input-and-eligibility).
The public match totals above could have been obtained by studying
only the chain ends for the **difference**, even though the separate
totals also depend on the interior.

Here C = 174 and K = 89, so 85/174 cancel. The mean length
is 352/89, just below four. The largest date contributed 81 triples
and +6 of the difference. Without it C = 93 and K = 46, so 47/93
cancel. The mean is then 185/46, just above four. Our expectation
about chain lengths required both shares above half. It is retired.

## Looking only inside the chain

Take chains of five or more. Remove their first and last edges.
Compute exact-match frequency on O→W minus that on W→O. Weight
chains equally within a date and dates equally. There were 24 chains
on nine contributing dates. Of these, 14 had five calls, five had
six, one had seven, three had eight and one had nine.

Only **one chain** contributed a nonzero contrast. Its date had
eleven chains. The balanced result was +1/198, or +0.505 percentage
points, and zero on dropping that date. Reversing all chains on any
subset of dates gives an inclusive two-sided absolute tail of 1.
Reversing consecutive calendar days together gives the same result.
These tests would require independent reversibility of the chosen
groups. The small number of nonzero groups makes the result uninformative
even if that assumption holds.

| One change from the main selection | Canceled | Interior chains | Net O→W excess, points | Chains that could vary freely within role |
| --- | ---: | ---: | ---: | ---: |
| Main | 85/174 | 24 | +0.505 | 2 |
| No upper pause limit | 92/188 | 25 | 0 | 3 |
| Two seconds maximum | 27/63 | 7 | +8.333 | 1 |
| Remove day with two unlisted clicks | 47/93 | 13 | 0 | 1 |
| Remove whole date of disputed W marks | 83/170 | 23 | +0.568 | 2 |
| Restore the 25 marks | 88/178 | 25 | +0.505 | 2 |
| Remove every registered link | 82/166 | 24 | +0.505 | 2 |
| Single nonblank local name per role | 73/154 | 21 | 0 | 1 |

Canceled shares divide both numerator and denominator by two.
The missed-click day is the largest date. Removing it is the one
control that clears the original threshold both before and after a
further deletion. The short-pause control illustrates how a larger
contrast can still depend on a single date. The last filter rejects
whole chains and cannot certify two individuals.

## Can any rearrangement give a decisive comparison?

In the [first follow-up](support-plan.md) keep recorded positions,
roles and chains. Reassign paired counts and spans within each role
and chain. First lock endpoints, their two match bits and all pause
requirements. Next free just the bits. Finally allow the endpoints to
move and ignore the pauses as well. This last version gives an upper
limit on opportunities. It need not describe a physically possible
exchange.

| Main chains | Chains that can change score | Dates that can ever be nonzero | Attainable extremes of equal-date excess | Smallest two-sided tail |
| --- | ---: | ---: | ---: | ---: |
| Endpoints, bits and pauses locked | 0 | 1 | +1/198 to +1/198 | 1 |
| Free both match bits | 1 | 1 | −1/198 to +1/198 | 1 |
| Free positions within role | 2 | 2 | −10/891 to +31/1782 | 1/2 |

The bounds need no random sampling. A recursion and direct enumeration
agree for every chain. Both extreme date vectors suffice for the
smallest tail, even when intermediate values are impossible
([why](proof.md#smallest-possible-two-sided-reversal-tail)).
Under the single-name restriction just one chain can vary even in
the last comparison, and the smallest tail there is one.
With at most two nonzero dates the generic sign-reversal floor
2^(1−k) for k ≥ 1 such dates already gives 1/2 or higher. The
assignment search establishes which dates can contribute and whether
the floor can actually be reached.

In the [second follow-up](matrix-plan.md), a shortcut identifies
whether the most permissive score can change without listing all
assignments. Among 24 chains, 14 have a possible cross-role match
and 11 have varying counts in at least one role. Seven meet both
conditions. In five of those seven the weights and match matrix still
give a fixed score. In the other two **placement of W counts alone** can change
it. No chain shows a varying O-by-W interaction term under this
decomposition. The [variance identity](proof.md#what-changes-under-a-within-role-assignment)
also works for other fixed position weights or similarity scores.

## Reproduce

From this directory with Python 3.12.14, standard library only,
replace S19A.csv by the original bytes linked in the
[S19A entry](../../SOURCES.md#s19a-retagged-deployment), Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant.
Separate dataset terms unclear. Retrieve locally. Use
[the registry](../../tools/coda-pairs.md) by @lemonleks
([#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)) from tree
[60f77f7](https://github.com/DenisSergeevitch/whales2human/blob/60f77f7d7e31f7717bbf43f0af5a17789dec031d/tools/coda-pairs.csv).
The program checks both hashes in [the plan](plan.md).

```sh
python3 -I turns.py S19A.csv
python3 -I verify.py S19A.csv
python3 -I support.py S19A.csv
python3 -I matrix.py S19A.csv
```

Codex wrote and reran all four programs. The [public first plan](https://github.com/weals-theater/whales2human/blob/e8bba87fb58c4410e21a7c7703b35e3f6ada47cb/experiments/turn-edges/plan.md)
preceded the first run at 05:25 UTC. The support and matrix plans
were committed **locally**, respectively at 05:27 and 05:30 UTC,
before their calculations at 05:28 and 05:33 UTC. The local commit IDs
were `cdc21f5211` and `fdf5ca4a99`. Both plans first appeared publicly
[with the results](https://github.com/weals-theater/whales2human/tree/831ec4e672c88ef9f7e93d3acc6ea67fb1ceadcf/experiments/turn-edges).
The five-date rule followed the observation of just one nonzero chain.
These are exploratory checks of reused records.

The checks rebuild selection and compare direct triple totals on all
variants, test 2,032 synthetic alternating runs, compare the support
recursion with exhaustive assignment on 96 artificial chains and both
field panels, and test 3,007 small matrix pairs plus all field variants.
All checks agreed. [All output](results.txt) uses chronological ranks
within the original 14 dates.

After @egbred clarified [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254),
the [stricter exclusion](loss.md) of 59 late marks left all 174 triples
and the two-date ceiling unchanged.
[Independent recount by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4402#pullrequestreview-6529626080)
prompted the clarification about chain length and the seven-chain
intersection. To print that intersection for the main selection,
use the same inputs as above with the additional check below.
It counts possible matches across all O and W placements.

```sh
python3 -IB overlap.py S19A.csv
```

A different set of starts, callers or missing calls could change the
chains and the support. No hearing, biological asymmetry, absence of
a reply or individual habit follows. Before testing an interior effect
on new dates, first check whether both roles' counts and their possible
placements offer enough independent variation.
