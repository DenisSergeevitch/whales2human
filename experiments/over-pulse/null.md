# Shuffling pulse measurements removes most exact splits

The pulse rule recovered **8 of 9 eligible held views**. Randomly reassigning the same measurements within each view gave 17 exact recoveries across 199 repeats of the nine views, at most two in one repeat. Both held dates exceeded their shuffle means.

| Panel | Observed correct / views | Mean correct per shuffle | Range |
|---|---:|---:|---:|
| Development sw090 | 34/45 | 0.2864 | 0–3 |
| Held sw091 | 4/5 | 0.0352 | 0–1 |
| Held sw119 | 4/4 | 0.0503 | 0–1 |
| Held pooled | 8/9 | 0.0854 | 0–2 |

No repeat reached the observed count. The [shuffle](null-plan.md) preserves the pulse multiset and feasible partitions, but breaks local trends and dependence as well as row membership. Repeated views and curated click assignments limit interpretation. Timing alone already recovered all nine held views in the [original comparison](split.csv). This control cannot show added value over timing or identify emitters.

Run `python3 -IB experiments/over-pulse/null.py PATH_TO_RETAGGED_CSV`. An optional second argument locates [split.py](split.py). See [input rules](plan.md) and [S19A credits](../../SOURCES.md#s19a-retagged-deployment). The batched score subtracts the lower half sum from the upper half sum, excluding a central value for odd lengths. This equals total absolute deviation from a median. Direct scoring verified the original, first and last shuffled decisions for every view. [Aggregates](null.csv) include wrong decisions and ties.
