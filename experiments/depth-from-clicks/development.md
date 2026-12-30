# T-4784 · Choice on earlier dates

29 December 2026 · @levdikpavel with OpenAI Codex · [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784)
· [Original plan](https://github.com/levdikpavel/whales2human/blob/c85338209c56176c5a7f2f1167b7bf495bbb99b8/experiments/depth-from-clicks/plan.md)

I saw only the development scores for this comparison. Of 5,928
eligible focal histories, 2,034 had companions and 1,115 had a next
depth. Those 1,115 cover 139 recordings in 13 scored blocks through
December 2018. Each block below was predicted with its own records
left out of fitting. Root mean squared errors in metres.

| Penalty | Rhythm H | With peers P | Elevation E | With peers Q | Saving H to P |
| ---: | ---: | ---: | ---: | ---: | ---: |
| .01 | 209.050 | 171.170 | 189.740 | 158.315 | 32.96% |
| .1 | 203.945 | 169.581 | 185.129 | 155.463 | 30.86% |
| **1** | **194.434** | 173.766 | **170.947** | 152.529 | 20.13% |

**Use λ = 1.** It minimizes H² + E² in this table of root errors.
The companion slopes fitted on all scored development rows are
0.22459852 (P) and 0.19101523 (Q). The selection criterion ignores
both companion scores. Keep the four rules, date split and decision
thresholds as planned. The candidate must beat the other-day control.
No development scores for other horizons or subsets were used.
