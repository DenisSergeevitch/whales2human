# Independent replay of rank withholding

[Plan](id-rankind-plan.md) · [Code](id_rankind.py) · [Aggregates](id-rankind.csv)

The [rankhold](id-rankhold-plan.md) implementation and this separate
integer calculation agreed on both initial ranks and all four stability
flags for all 43 evaluations. The SHA-256 of the planned ordered records
was `612efac453a445e760f5a47362ad302fe041fa7260ef7c1d3fe10e701c84a596`.

Both sides retained all 22 agreements in the first bout. In the second,
requiring both stable retained 11 of 21 including **one disagreement**.
It withheld three agreements. Requiring only a stable retained eight
disagreements in 20, only b stable one in 12. Increasing the deletion
budget from one to two changed no stability flags. The zero-disagreement
criterion failed.

The eligibility check uses the earliest and latest admissible cuts.
Three groups are possible exactly when these cuts differ by at least
three positions. For a sorted group the absolute loss equals the sum
of its upper half minus the sum of its lower half, ignoring the middle
value at odd sizes. Every deletion subset was refit, including deletions
of repeated values at different indices. Timing reconstruction is shared
with [@weals-theater's #3321](paired-profiles/README.md). This checks
implementation on one date, without independent caller labels.

## Replay

Use [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al.
and DSWP and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
pair table per the [original inputs](paired-profiles/README.md).
Place the deployment file under S19A and the pair file as
`coda-pairs-62225543.csv` in the input root. Temporary symlinks supply
the paths for views.py which verifies both inputs.

```sh
python3 -IB experiments/id_rankind.py "$INPUTS"
```
