# The unchanged interleaving search recovers 32 of 40 attempted offsets

[Plan](id-clockbaseout-plan.md) · [Code](id_clockbaseout.py) · [All 200 rows](id-clockbaseout.csv)

The [#3534 search](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/search.py) missed the [transfer floor](id-clocktransfer-plan.md) even with the original additions. At least 33 recoveries in 40 attempts were required. Neither corruption condition recovered an offset. Artificial insertion failures cannot establish an absence of common sounds.

| Condition | Lists scored | Hits or negative triggers | Wrong positive offsets |
|---|---:|---:|---:|
| Unchanged blank | 40 | 0 | — |
| Original four copies | 39 | 32 | 0 |
| Joint omission and slope | 39 | 0 | 0 |
| Two original copies | 39 | 0 | — |
| Endpoint omission and slope | 39 | 0 | 0 |

Pair 4 had no qualifying placement within 40 draws. Its blank was scored. The other four rows have empty minutes and zero indicators. Each positive retains all 40 attempts in its denominator. Removing any one date drops one pair and leaves 31 or 32 original recoveries among 39 attempts, both below 23/28. All other indicators remain zero. These results provide the comparator for the capped method.

## Selection and replay

An independent parse of [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) by Tiago A. Marques and the original tag teams including DSWP produced 119 qualifying tags across 92 date codes. No two qualifying lists had identical sorted unique elapsed times. Greedy spacing retained 81 dates and hash ordering left one unpaired. The 80 ordered ASCII tag names separated by single LF bytes without a trailing LF have SHA-256 `07f0175070baada45efde47657c604643a83002265d7be7ef7be64c00dc5ca94`. Date codes are proxies. Spacing alone cannot establish encounter or animal independence.

Follow [input instructions](id-clockloss.md) for clall.txt and @raphaelorlev's pinned search.py in an external directory. Using Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1 run `python3 -IB experiments/id_clockbaseout.py "$INPUTS"`. The [loader](id_clockloss.py) supplies the checked parent and original algorithm. The script reselects lists from the same verified file and never exports tag times. Expected CSV SHA-256 is `e15f97d766c7aa30d2a99161d8a93d849c5b6527975815e9121f24a2ff8ef863`.
