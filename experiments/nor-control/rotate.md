# The order check also passes three other pairs

The [six-gap rotation](rotate-plan.md) failed the 248 prediction. In the late half of 248b, none of 1,615 eligible queries matched 248a, even in original order. Three other pairs passed the bilateral count gate. This control keeps two six-gap fragments and the exact mean. It changes their join.

Each entry gives original / rotated hits in the early and late query halves. Targets span their full lists.

| Query → target | Early | Late |
|---|---:|---:|
| 248a → 248b | 271 / 0 | 348 / 0 |
| 248b → 248a | 611 / 0 | 0 / 0 |
| 241a → 241b | 23 / 0 | 19 / 0 |
| 241b → 241a | 27 / 0 | 22 / 0 |
| 241a → 243a | 1229 / 1 | 1518 / 0 |
| 243a → 241a | 1028 / 2 | 1728 / 1 |
| 241b → 243a | 30 / 0 | 17 / 0 |
| 243a → 241b | 26 / 0 | 25 / 0 |

No other pair passed in this selected subset. The [counts](rotate.csv) include hits common to both orders. Passing requires raw ≥10 times the larger of one and rotated hits in every half and direction. This omits the main search's rank condition. Prior evidence of different animals on 241 and partial duplication involving 243a limits interpretation to matching recorded sequences.

Run `python3 -IB experiments/nor-control/rotate.py PATH_TO_CLALL` with NumPy and SciPy. Credit Tiago A. Marques and the original tag teams for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The search uses exact decimal input ticks and an inclusive maximum-coordinate radius. Nearest-neighbor distances reproduced all 40 rows. Original counts and denominators matched the [main search](plan.md).
