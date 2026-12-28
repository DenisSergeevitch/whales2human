# Does earlier visibility track a changing side?

**Insufficient support.** Outside all ten-minute blocks used in the matched panel, only one train pair on one receiver changed its predicted side. Both predictions were correct and both later-window predictions were wrong. That contrast rests on two events on a single evening, below the [planned](flip-plan.md) three evenings. Omitting 15 December 2023 leaves none.

| Panel | Earlier decisions / singletons | One decision per group | Fixed repeated | Changing | Both windows decide |
|---|---:|---:|---:|---:|---:|
| All close-only | 272/443 | 132/219 | 26/40 | 6/13 | 159 |
| Disjoint blocks | 53/85 | 28/41 | 5/10 | 2/2 | 33 |

The three middle columns give correct / decided. The 13 changing decisions in the full panel came from six groups over four evenings. Balancing predicted sides within group, groups within evening and evenings equally gave 53.1% for earlier visibility versus 43.8% for earlier projected arrival. Omitting 15 December reversed that comparison to 37.5% versus 58.3%. Repeated fixed-side groups scored 60.4% versus 54.0% overall and 50.0% versus 62.5% in disjoint blocks.

Reclassifying groups on common decisions left seven changing windows in three groups on three evenings overall. Earlier and later visibility each scored 4/7 and 58.3% balanced. Earlier won two of four disagreements, both in the one disjoint group. The evidence cannot distinguish time direction from persistent differences in visibility. Selection and projections use full records.

[Counts and omissions](flip.csv) · [Code](flip.py) · [Transfer panel](transfer-plan.md) · [WhaleSonic inputs](../peak-restarts/plan.md). Run `python3 -IB experiments/peak-survivor/flip.py`. Independent binary-search and direct counts gave identical decisions including abstentions. The singleton denominator repeats across strata. Events can contribute to multiple receiver groups.
