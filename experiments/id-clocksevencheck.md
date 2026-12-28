# The added seven-click search on the shortest transfer pair

[Plan](id-clocksevencheck-plan.md) · [Code](id_clocksevencheck.py) · [Counts](id-clocksevencheck.csv)

Pair 1 had the smallest combined unmodified list length after excluding indices 27 and 37. Both placements succeeded. This check covers **only the added consecutive seven paths** in [the comparison](id-clockseven-plan.md). The full algorithm can also find origins through the previous eight-click rule.

| Condition | Unique origins | Winning minutes | Veto | Decision |
|---|---:|---:|---|---|
| Blank | 0 | 0 | No | Hold |
| Two | 3 | 2 | No | Hold |
| First | 5 | 3 | No | Correct |
| Last | 6 | 4 | No | Correct |
| Interior | 4 | 2 | No | Hold |
| Random | 0 | 0 | No | Hold |
| Rival | 14 | 4 | Yes | Hold |

Every origin came from the forward scan. The rival produced four separated minutes in its strongest band, but qualifying band edges differed by more than two seconds. There were no wrong offsets. These artificial insertions into one pair check implementation only.

The independent matcher enumerates all 27 first-three-step patterns on the receiver. The third source elapsed time is at most 6 s, so 8 ms covers the maximum slope contribution plus tolerance. The tree lookup uses 1 ns extra for roundoff. Exact interval intersections decide each match. Each remaining receiver step branches across all three allowed advances. A separate band recount checked the winning count and edge against #3534 in every condition. Synthetic spot checks accepted a three-index advance and rejected four, and verified the veto stays off at 2 s and turns on at 2.001 s.

Use the [transfer inputs](id-clocktransfer.md) from [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) credited to Tiago A. Marques and the original tag teams including DSWP, and @raphaelorlev's pinned [#3534 search](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/search.py). Run `python3 -IB experiments/id_clocksevencheck.py "$INPUTS"` with Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1. The script reuses the transfer loader and planting code without reading primary predictions.
