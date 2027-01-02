# The transfer loss survives a separate optimizer

[Plan](refit-plan.md) · [Code](refit.py) · [Losses](refit.csv) ·
[Decisions](refit-decisions.csv). The 11 additional groups contributed
312 pairs, 77 role changes and six held units. Adding shape increased
equal-unit loss from 0.518588 to 0.743151 nats and pair-weighted loss
from 0.548057 to 1.207191. Gain stayed negative after every unit
omission, closest to zero without 2 March 2015 (−0.012442). Types absent
from training supplied 98 pairs across only two units.

| Cutoff | Model | Correct / issued | False changes | Missed changes among issues | False Focal 1 |
|---|---|---:|---:|---:|---:|
| .5 | Baseline | 239 / 312 | 13 | 60 | 40 |
| .5 | Extended | 210 / 312 | 70 | 32 | 61 |
| .9 | Baseline | 2 / 3 | 1 | 0 | 1 |
| .9 | Extended | 25 / 65 | 40 | 0 | 30 |

The [shared roster](transfer.py) fixes the extra groups and blocked
links. The independent computation uses [decimal training features](check.py),
decimal test intervals and a least-squares root of the logistic score.
A separate replay with transfer.data and [model.fit](model.py) agreed
within 1e−7 for 40 losses and exactly on issued and error counts.
Decoding assumes a known previous label. No new encounter or animal
identification follows from this computational check.

Use the [original inputs](../tempo-merge/plan.md). An optional third
argument locates transfer.py in another checkout.

```sh
python -IB experiments/role-jump/refit.py s19a.csv DominicaCodas.csv
```
