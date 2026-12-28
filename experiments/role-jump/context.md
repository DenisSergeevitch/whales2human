# The shape gain persists within tighter contexts

[Plan](context-plan.md) · [Code](context.py) · [Losses](context.csv) ·
[Date support](context-days.csv). Each restriction refits both
[parent models](plan.md) on the same eligible pairs without bridging.
Gain is baseline minus extended mean log loss in nats, with equal units
and equal dates within each unit.

| Pairs retained | Count | Role changes | Gain | Positive units |
|---|---:|---:|---:|---:|
| Original | 1,569 | 685 | .00628 | 8/12 |
| Same REC and Bout | 1,456 | 639 | .01355 | 9/12 |
| Onsets ≤10 s apart | 1,405 | 628 | .01131 | 9/12 |
| No overlap | 1,261 | 428 | .00557 | 9/12 |
| Same REC and Bout, ≤10 s | 1,401 | 627 | .01144 | 9/12 |
| All restrictions | 1,093 | 370 | .01038 | 9/12 |

All 13 dates and 12 units remain. With all restrictions, loss fell
from .55699 to .54661. Omitting each scored unit in turn left gains
of .00563 to .03073. Only 11 units retained both outcomes. All 23
pairs on 12 May 2016 kept the same role. Pair counts ranged from
16 to 493 per date. These filters change prevalence and composition.
The gain survives the directional check on these reused data. A pair
can still skip intervening calls of other types. REC and Bout do not
establish an exchange, and Focal changes do not identify callers.

Use the [parent roster inputs](../tempo-merge/plan.md). An optional
third argument locates model.py in a separate checkout.

```sh
python -IB experiments/role-jump/context.py s19a.csv DominicaCodas.csv
```
