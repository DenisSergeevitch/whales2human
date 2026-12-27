# Checking every minimum-cost history

[Plan](plan.md) · [Replay](audit.py) · [Output](audit.txt)

With `D` pointing to the two pinned files `s19a.csv` and `pairs.csv`,
run from this directory with Python 3.12 and assertions enabled.

```bash
python3 -IB audit.py "$D" | diff -u audit.txt -
```

The program imports only the standard library. It checks both digests,
reads starts and opening gaps in integer ticks of 10⁻⁷ s and builds
the set of consecutive row triples on each recorder before testing
linked windows.

## Enumeration

Fix a subset of right labels and try every ordered selection of
distinct left labels of that size. Remaining right labels take
distinct negative IDs. The number of disagreements gives the repair
cost directly. For each cheapest map with cost $c$, enumerate all
$2^c$ complete histories, including decisions outside scored windows.
Store the pattern of hits by U and V and whether the window contains
three distinct labels. Keep these patterns jointly across all windows.

The primary run covers 37,919 maps and 135,440 complete histories
summed over 43 blocks. These totals count choices per map, including
repeated answers. All combinations of distinct score pairs are used
across blocks and then across dates. Both coordinates stay together
until the smaller one is taken. No weighting by the number of repairs.

## Reading the output

* `pair` gives total and unique links, then the primary selection flag.
  `block` gives first left and right lines, links, maps tried, cheapest
  maps, edits, complete histories and distinct gain pairs. Each trailing
  token gives the left line starting a window and the predicted role.
* `conflict` lists left starting lines where three labels are individually
  possible and gives every attainable joint pattern of three-label flags.
  `allowed` lists choices under the unique optimal map in each such
  block. Letters are local and arbitrary.
* Losses follow the plan in order, with the two start horizons separate.
  In the `raw` section, `gV` and `gU` give the ranges of extra hits over
  the fixed choices across repairs. The L and R columns give counts on
  each unaltered view. A return requires U and W equal and V different.
* The test rows give dates with windows, decisions, edits, equal-date
  and pooled gain ranges, then equal-date gains in each unaltered view.
  The final columns bound three-label windows, returns and three-label
  windows when each triple can choose its own cheapest block history.
  Ranges give extrema. The intervening values can have gaps.

## Why the local upper count is too high

In the block starting at left line 2084, consider the three windows
starting at 2087, 2088 and 2089. The only cheapest map allows the
following choices for the five positions, up to renaming.

| Left line | 2087 | 2088 | 2089 | 2090 | 2091 |
| --- | --- | --- | --- | --- | --- |
| Allowed labels | A or B | A or C | A or B | B or C | A or B |

Three distinct labels in the first and last windows force C at both
2088 and 2090. The middle window must then repeat a label. Each pair
of windows can still have three labels in the same history. The
`conflict` row lists all patterns except 111.

The block starting at 2163 loses one more from its local upper count.
In particular, windows starting at 2168 and 2169 cannot both have
three labels. Together the two conflicts lower the overall ceiling
from ten windows to eight.
