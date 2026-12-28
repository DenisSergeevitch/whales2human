# Does one direction suffice?

Choosing the sharper first half gave 38 correct and 29 wrong choices in 232 tracks. Requiring first q ≥2 retained 158 tracks but still gave **78 false accepts after reference removal**. Neither ocean reached the [planned](pick-plan.md) precision or removal targets. The Atlantic also missed the coverage target.

| Direction and subset | Retained | Correct | Wrong | Hidden accepts | Precision | Issued / eligible |
|---|---:|---:|---:|---:|---:|---:|
| First only | 232 | 38 | 29 | 97 | 56.7% | 28.9% |
| Oracle | 232 | 37 | 20 | 88 | 64.9% | 24.6% |
| First only, first q ≥2 | 158 | 32 | 20 | 78 | 61.5% | 22.4% |
| Oracle, same 158 | 158 | 31 | 14 | 71 | 68.9% | 19.4% |
| Oracle, clear by #3412 | 88 | 18 | 5 | 46 | 78.3% | 9.9% |

The directions disagreed on 73/232 tracks and 58/158 with first q ≥2. On this latter screen the Atlantic had 24/38 correct decisions and 62/181 hidden accepts across ten retained weeks. The Pacific had 8/14 and 16/51 across eleven. Excluded tracks count as abstentions. Conditional on retaining the query, pooled hidden acceptance was 78/158 (49.4%).

[Rule 17](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/plan.md) uses own later quality to choose a direction for an established track. Even the hidden-reference oracle here keeps that information. Only the first-only rule avoids it when choosing direction. All comparisons still use retrospective tracks and pace, with uncertain overlap and source identity. A field test would need candidate construction independent of the later track.

[Ocean aggregates](pick.csv) · [Code](pick.py). Run `python3 -IB experiments/ipi-rivals/pick.py "$TABLE"` on [@rskvazh's pinned table](plan.md). The direction change column compares the two selectors within each retained subset.
