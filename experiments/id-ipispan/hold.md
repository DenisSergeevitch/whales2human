# The 0.100 ms failures span two groups and three weeks

[Protocol](hold-plan.md) · [Omission counts](hold.csv) · [#3603 inputs and S-AEON credits](../recheck-company-identity-conflicts/plan.md)

The independent replay agrees with the [fixed graph totals](result.txt). Three of 150 components fail the strict pairwise spacing rule. They contain eight of 365 edges. Every edge stays within its recorder-week, so removing all crossing edges changes nothing. The two panels in the CSV coincide.

| Omission | Runs | Edges left | Components left | Components spanning ≥0.100 ms | Edges in those components |
|---|---:|---:|---:|---:|---:|
| None | 1 | 365 | 150 | 3 | 8 |
| One group | 11 | 262–365 | 104–150 | 1–3 | 2–8 |
| One recorder-week | 56 | 319–364 | 136–149 | 2–3 | 5–8 |

Two groups have no fixed edges. Only two other groups and three weeks affect the failure count. Every single omission retains a violation at 0.100 ms. The secondary prediction fails even before omission, with zero spans reaching 0.200 ms. Thus the fixed links alone leave a shared centre possible in every component at strictly less than 0.100 ms error per observation. This descriptive result on selected peaks cannot establish a common emitter.

Use Python 3 and the Git objects required by #3603. The script checks the 22 input hashes. Ordinals are one-based within sorted groups or sorted group-week strings.

```sh
python3 -IB experiments/id-ipispan/hold.py > experiments/id-ipispan/hold.csv
```
