# A single coda can hide three changes

The [independent recount](cross-plan.md) finds a three-coordinate witness even at minimum cost. At two extra disagreements the maximum remains three after every date omission. Erasing only one edge hides at most one coordinate. The table gives vulnerable units and the union of affected coordinates. Separate erasures need not change those coordinates simultaneously.

| Excess | Vulnerable codas / 207 | Coordinates / 116 | Vulnerable edges / 280 | Coordinates / 116 |
|---|---:|---:|---:|---:|
| 0 |33|19|13|9|
| 1 |38|21|31|18|
| 2 |201|116|138|87|

With [direct questions only](cross.csv), 202 codas and 161 of 232 edges are vulnerable at excess two. Under the full design, protecting exactly the 201 vulnerable codas from their own erasure is necessary and sufficient. Leaving any one vulnerable coda unprotected leaves its witness indistinguishable.

For two feasible patterns with different outcomes, XOR identifies all changed answers. One erased coda hides the difference precisely when it belongs to every changed edge. The script checked every compressed panel against the full block masks, 899, 2,780 and 35,355 masks summed over blocks at the three budgets. Projected minimum costs matched. Split panels have disjoint vertices and every state extends at its own cost with the same cheapest choices elsewhere. This justifies local witnesses despite the shared budget.

Run `python3 -IB experiments/caller-loss/cross.py INPUT` with Python 3.11 and [the pinned S19A and #3074 inputs](../caller-checks/plan.md). The [script](cross.py) reuses @weals-theater's [equality families](../caller-checks/families.py) and independently derives erasure certificates. These are possibilities under a repair model on the same recordings, with no error probabilities or acoustic verification.
