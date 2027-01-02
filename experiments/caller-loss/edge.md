# A single missing comparison affects at most one coordinate

At E = 2, **138 of 280 distinct comparisons** can each leave a score undetermined. Across separate erasures the vulnerable coordinates cover 87 of 116 triples. No single erasure changes two coordinates. This maximum stays one after any date omission at all three budgets.

| Excess disagreements | Vulnerable edges | Union of affected coordinates | Maximum simultaneous |
|---:|---:|---:|---:|
| 0 | 13 | 9 | 1 |
| 1 | 31 | 18 | 1 |
| 2 | 138 | 87 | 1 |

Under the [edge plan](edge-plan.md), two feasible patterns can disagree only on the missing comparison. The score for a triple is UW equality minus VW equality. Each of the 232 distinct direct comparisons has a unique ending W and enters only that triple's score. A direct edge can also serve as another triple's UV. Its UV role contributes no score term. The remaining 48 UV-only edges therefore never change a score by themselves.

Run `python3 -IB experiments/caller-loss/edge.py INPUT_DIRECTORY` with the [parent inputs and credits](../caller-checks/plan.md). The [date counts and omissions](edge.csv) reuse the same 447 links. Grouping all patterns by the remaining bits verified the one-bit lookup in every panel. This measures structural vulnerability given feasible equality patterns, without observing any new caller labels.
