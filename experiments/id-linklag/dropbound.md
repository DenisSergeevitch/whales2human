# The shared-mark rule reaches the spacing ceiling

Removing both clock and rival checks recovered **no additional listed partners**. All 30 date, direction and lost-position counts matched the [shared-mark result](drop.txt). In each direction 1,423 of 1,830 deletion trials allowed an ordered four-mark match. Among 366 pairs, 273 survived losing any one click.

| Date | Pairs | Every loss passes | Exactly one passes | None passes |
|---|---:|---:|---:|---:|
| 2014-04-29 | 86 | 64 | 12 | 10 |
| 2015-03-31 | 216 | 155 | 40 | 21 |
| 2015-04-01 | 64 | 54 | 6 | 4 |
| Total | 366 | 273 | 58 | 35 |

The same counts apply in both directions. No alignment omitting different positions on the two sides passed. For a loss at position i, the relevant offsets are therefore the original five same-index time differences with entry i deleted. The criterion requires their range to be at most 1 ms. The 273 pairs already within that range on all five pass for every loss. Another 58 require a particular deletion to bring the range down, contributing 23, 9, 8, 9 and 9 successes respectively at positions 1 through 5.

Thus 35 pairs account for 175 failed trials per direction and the 58 conditional pairs for 232 more. Relaxing the clock alone cannot repair these failures. The calculation measures compatibility of listed pairs only. It cannot certify retrieval without the list or identify an emitter.

[Plan](dropbound-plan.md) · [Code](dropbound.py) · [Counts](dropbound.csv). Run `python3 -IB experiments/id-linklag/dropbound.py "$S01"` using the [parent inputs](../coda-sequence-links/README.md). Pair survival counts repeat across position rows.
