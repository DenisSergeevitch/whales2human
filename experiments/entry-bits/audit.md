# Independent prefix census

**Stop at coverage.** Only four dates (sw061b, sw078a, sw085a and sw090a) have both marked start classes among clicks 4–6. The [plan](plan.md) requires at least five. The 832 distinct focal rows pass the separate minimum of 100. No model was fitted.

| Clicks | Focal rows | Queries | Other | Own | No start marked |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4–6 | 832 | 1,778 | 320 | 11 | 1,447 |
| 4–6 after edge exclusion | 759 | 1,614 | 314 | 11 | 1,289 |
| 3 | 883 | 883 | 177 | 2 | 704 |

[Audit output](audit.txt) includes every tag and position. Each primary row contributes once to the row count and up to three times to the query counts. Edge columns retain queries whose recording has an in-bounds start at or beyond the deadline. The next start itself can cross a recording boundary. Missing marks do not establish silence.

[The independent script](audit.py) sorts all in-bounds starts on each tag. The preceding and following rows suffice to check the closed censoring window because that window contains the focal onset. For all 883 click-three queries, the absolute log-gap difference equalled the larger sorted log gap minus the smaller. Thus the feature cannot expose their order. A nonlinear transformation could still change a linear fit.

Repeat from the repository root with the [S19A](../../SOURCES.md#s19a-retagged-deployment) file named by the plan. This recount reuses the same dates.

```sh
python3 -IB experiments/entry-bits/audit.py "$S19A" | diff -u experiments/entry-bits/audit.txt -
```
