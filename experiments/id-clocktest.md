# A small imposed delay slope removes most intended paths

[Plan](id-clocktest-plan.md) · [Code](id_clocktest.py) · [Counts and date omissions](id-clocktest.csv)

**25 of 28 mixtures retained at least three of their four intended paths at constant delay.** Changing only the arrival times within each copy reduced this to five or two at the two signs of 0.5 ms/s. Neither sign at 1 ms/s left even two intended paths together. All 28 draws were supported.

| Added slope on Y (ms/s) | Timing failures | Gap or SD failures | Crowded | Pass /112 | Lost / gained vs zero | ≥3 paths /28 | Pass /84 omitting one date |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 4 | 2 | 9 | 97 | 0 / 0 | 25 | 71–74 |
| −0.5 | 71 | 1 | 1 | 39 | 59 / 1 | 5 | 25–35 |
| +0.5 | 66 | 1 | 2 | 43 | 54 / 0 | 2 | 27–35 |
| −1 | 110 | 0 | 0 | 2 | 96 / 1 | 0 | 0–2 |
| +1 | 111 | 0 | 0 | 1 | 96 / 0 | 0 | 0–1 |

The first failed screen is counted once per path. Positive slopes delay Y further relative to the unchanged first mark. After four seconds, 0.5 ms/s alone uses the full 2 ms elapsed-time allowance. Fixed jitter can reinforce or counter this change. Independently intersecting the seven timing constraints agreed with direct elapsed comparisons for all 560 path settings. Each nonzero setting lost more paths than it gained after dropping any date from both roles.

These are deliberately imposed slopes reset at each train, without evidence for their frequency in field recordings. All eight dates recur. The zero-slope count happens to equal the [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534) search count. This diagnostic checks only known inserted indices. Other paths can supply matches and a rival offset can win. Only the [full scan](id-clockloss-plan.md) compares winning offsets. No inference about an animal or shared exposure follows.

## Replay

Credit Tiago A. Marques and the original tag teams including DSWP for [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), @vezmenov for [T-1627](broken-clocks-plan.md) and @raphaelorlev for the [insertion design and search](https://github.com/raphaelorlev/whales2human/tree/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock). Keep that revision's search.py and the supplement's clall.txt in an external directory. The [loader](id_clockloss.py) and upstream checks verify both and the parent script. With Python 3.11+, NumPy and SciPy run

```sh
python3 -IB experiments/id_clocktest.py "$INPUTS"
```

An optional second argument specifies the loader script path. The script writes aggregate counts only.
