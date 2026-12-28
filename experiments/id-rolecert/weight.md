# The sign depends on the weighting question

[Plan](weight-plan.md) · [Per-date counts and bounds](weight.csv) · [#3606 and S19A credits](../role-envelope/README.md)

A uniformly sampled retained start has positive mean gain throughout the allowed role maps. Giving every date the same weight permits either sign. This difference remains after excluding the largest date. All gains are bits per start.

| Weight | Starts | Recorded | All pairs exchanged | Coherent range | Minimum flip | Minimum locks |
|---|---:|---:|---:|---:|---:|---:|
| Date | 1,209 | −0.002471 | +0.000960 | −0.011051 to +0.009520 | 2 | 7 |
| Start | 1,209 | +0.025997 | +0.023503 | +0.013579 to +0.035711 | impossible | 0 |
| Date without largest | 235 | −0.006958 | −0.001899 | −0.014950 to +0.006104 | 4 | 3 |
| Start without largest | 235 | +0.013799 | +0.034015 | +0.002521 to +0.045159 | impossible | 0 |

The largest date contributes 974 starts, 24 of 65 pairs and 62.55% of the start-weighted interval width. Its minimum is +0.016247. Of eight dates, five are positive for every map and two always negative. The latter have just six and one starts. Only the 54-start date spans zero on its own and it accounts for 57.99% of equal-date width.

The script reproduces the published equal-date interval. It sums scene extrema under each weighting and uses exact swap-count and lock-count recursions on the same scores. Locks preserve the recorded sign only if confirmed as recorded. Removing a date freezes training. Reused histories and capped role maps limit both conclusions to this panel.

Run with Python and NumPy from the repository root using the pinned #3606 input. Date ordinals follow sorted scored dates. Per-date scores are within-date means. Width shares refer to the indicated panel and weighting.

```sh
python3 -IB experiments/id-rolecert/weight.py retagged.csv > experiments/id-rolecert/weight.csv
```
