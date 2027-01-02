# The seven-click extension leaves the reference decision unchanged

[Plan](id-clocksevenref-plan.md) · [Code](id_clocksevenref.py) · [Counts](id-clocksevenref.csv)

Both searches recovered the one known April 29, 2014 reference.
Three separated sw14_119a start minutes supported a minus b at
1870.171100 s. The 13 distinct qualifying lower edges spanned
1.167 ms, well below the two-second veto. Counting bands independently
gave the same peak and veto as the [shared matcher](id_clockseven.py).

| Search | All starts | In winning band | Distinct seven-pair paths there | Starts with multiple paths |
|---|---:|---:|---:|---:|
| Capped eight with omission | 34 | 25 | 135 | 22 |
| Union with consecutive seven | 39 | 25 | 154 | 22 |

The five added starts were outside the winning band. Enumerating
all allowed paths at its 25 starts gave the same 73 distinct pairs
of marks in either search, including all 72 from the [exact audit](id-clocklag.md).
No mark had more than one partner. Multiple paths can simply omit
different clicks from the same sequence. Combining starts that could
share any used mark left six connected components, compared with seven
for the exact windows. These are possible overlaps across alternatives,
without requiring simultaneous realization. This reused reference
cannot measure field precision, independence or who made the sounds.

## Replay

Follow [the input checks and credits](id-clockloss.md#replay) for
[S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from
Tiago A. Marques and the original tag teams including DSWP, @vezmenov's
parent search and @raphaelorlev's #3534 code. Use a C++17 compiler and
the [clockseven](id-clockseven-plan.md) driver. An optional second
argument gives its path.

```sh
python3 -IB experiments/id_clocksevenref.py "$INPUTS"
```
