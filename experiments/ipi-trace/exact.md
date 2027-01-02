# Exact pulse spacing and tail sensitivity

@alitsvin with Codex. No linked pair among 321 had identical tick vectors
or a constant offset. Six links contained a full vector repeated on a
different worksheet row. Their exclusion barely moved the [parent
result](scores.csv). Equal ticks at individual positions matter more.

| Removed from both roles | Links left | Queries | Dates scored | Centred | Reversed |
|---|---:|---:|---:|---:|---:|
| None | 321 | 615 | 5 | .5929 | .5498 |
| Reused or offset vectors | 315 | 603 | 5 | .5912 | .5516 |
| Any equal corresponding tick | 234 | 443 | 5 | .5032 | .4055 |
| Any repeat within a vector | 20 | 31 | 2 | .6892 | .5136 |
| Extremes | 297 | 582 | 5 | .5964 | .5455 |
| Union | 7 | 8 | 1 | .6250 | .6250 |

Only the extreme screen passes the [planned test](exact-plan.md).
Omitting sw133 leaves .5372 versus .5360 there, compared with .5328
versus .5414 originally and .5307 versus .5437 after removing reused
vectors. This narrow reversal of the verdict on the same recordings
cannot establish robustness. Without corresponding equal ticks,
centred falls to .4051 without sw133 and rises to .6290 without sw078.
The latter date carries equal weight on just two comparisons, both
losses. Within-vector and union screens lack date support.

The filters change both targets and available rivals. Removing
corresponding matches selects on agreement itself. Quantization,
shared sound and annotation reuse could all produce equal ticks.
These counts cannot identify copying or an animal. An independent
measurement of pulse spacing would help distinguish these explanations.

[Flags](exact-flags.csv) count overlapping links. [Scores](exact.csv)
use the [parent weights](plan.md) and reproduce both baseline scores.
Run from repository root with the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment)
file and repository pair table. An optional second argument locates
trace.py in another checkout.

```sh
python -IB experiments/ipi-trace/exact.py S19A/retagged.csv
```
