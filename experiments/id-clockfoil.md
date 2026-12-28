# Endpoint check on the smallest clockflex pair

[Plan](id-clockfoil-plan.md) · [Code](id_clockfoil.py) · [Counts](id-clockfoil.csv)

Pair 19 (sw02_240, sw03_197) had the fewest combined original marks,
3,092 and 5,637. With seed 363919 the independent search gave:

| Condition | Unique origin pairs | Winning separated minutes | Trigger |
|---|---:|---:|---:|
| Unchanged | 0 | 0 | 0 |
| First two trains | 2 | 2 | 0 |
| Four additions | 4 | 4 | 1 |
| Joint loss and delay slope | 4 | 4 | 1 |

The positive triggers include the planted-offset check. All counts matched the primary scan. This one pair cannot establish
performance on dense lists.

The endpoint enumeration uses the longest possible elapsed time of
14 s stretched by 1.001 plus 2 ms, with 1 ms lookup padding. Inner
lookups have 1 ns padding. Only the exact slope interval intersection
decides membership. Both directions and all six skipped interior
positions contribute to one set. The independent peak agreed with
the #3534 peak on these sets.

Follow [clockflex](id-clockflex-plan.md) using the [loader](id_clockloss.py)
with external clall.txt and [@raphaelorlev's pinned search.py](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/search.py).
Credit Tiago A. Marques and the original tag teams for
[S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and
@vezmenov for [T-1627](broken-clocks-plan.md). The inputs and
planting procedure are shared. Only search and counting are independent.

```sh
python3 -IB experiments/id_clockfoil.py "$INPUTS"
```

An optional second argument supplies the loader path.
