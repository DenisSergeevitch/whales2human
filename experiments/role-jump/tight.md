# Short gaps and consistent context did not rescue transfer

The strict screen kept 167/312 pairs (29 changes) in 10 of 11 groups across all six recording units. Equal-unit loss increased from 0.479113 to 0.615169 nats with shape. All screens showed negative gains under both weightings. The [full table](tight.csv) gives each unit and screen. Gains below are baseline minus extended loss.

| Test screen | Pairs | Unit gain | Pair gain | Baseline errors/issued | Shape errors/issued |
|---|---:|---:|---:|---:|---:|
| All | 312 | −0.225 | −0.659 | 1/3 | 40/65 |
| Same recording and bout | 225 | −0.219 | −0.563 | 1/3 | 19/27 |
| Gap ≤10 s, also with same recording and bout | 176 | −0.152 | −0.335 | 1/3 | 11/16 |
| No overlap | 303 | −0.218 | −0.655 | None issued | 38/61 |
| All three restrictions | 167 | −0.136 | −0.311 | None issued | 9/12 |

On the strict subset, three units improved and three worsened. The largest loss came from 2 March 2015 (61 pairs, gain −0.872317). All 12 shape decisions at 0.9 came from this unit, including six false Focal 1 assignments among eight such assignments. The baseline abstained throughout. These errors concentrate on one recording unit and cannot establish general behavior or caller identity.

[Plan](tight-plan.md) · [Code](tight.py) · [Inputs and credits](../tempo-merge/plan.md). Run `python3 -IB experiments/role-jump/tight.py "$R" "$C"`. Only test masks change after the [transfer fits](transfer-plan.md). The unfiltered gains reproduce the original results.
