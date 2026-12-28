# Earlier arrival depends on which evenings and gaps qualify

[Plan](mask-plan.md) · [Both arms and omissions](mask.csv) · [Parent modes and S09 credits](../peak-restarts/plan.md)

The primary replay matches [the singleton scores](scores.csv). For close windows, the earlier remote projection gets 124/239 correct versus 106/239 for earlier local. Giving each evening equal weight reverses this comparison. One evening contributes a single close case won by local. Removing it raises remote accuracy from 38.93% to 51.90%.

| Close arm | Remote hits / one represented | Remote, all evenings | Evenings with ≥10 singleton events | Remote vs local on those evenings | Remote minus local after one more omission, pp |
|---|---:|---:|---:|---:|---:|
| M primary | 124/239 | 38.93% | 3 | 51.90% vs 47.26% | +1.12 to +8.12 |
| S wider tolerance and adjusted gaps | 89/172 | 38.93% | 3 | 51.91% vs 50.89% | −1.52 to +3.80 |
| N narrower wide comparator | 38/73 | 48.99% | 3 | 48.99% vs 51.71% | −15.45 to +14.25 |
| B omit early remote B3 | 99/180 | 41.19% | 3 | 54.92% vs 44.65% | +7.08 to +15.41 |
| BL omit early B3 on either side | 29/60 | 29.53% | 2 | 50.73% vs 40.97% | +5.00 to +14.52 |
| F false cutoff | 25/44 | 58.06% | 2 | 55.83% vs 45.00% | −5.00 to +26.67 |

Only M and B pass the close comparison on substantial evenings through every omission. Neither passes with all evenings. N changes the comparator alone, illustrating selection sensitivity. BL and F lack three substantial close evenings. Wide M gives 57/102 correct and drops from 66.04% to 54.72% after excluding the one-event evening. These overlapping panels cannot isolate a picker mechanism.

Run from repository root with Python 3.11. The CSV counts represented trains per window and reports means over events then evenings. Each arm applies its own evening minimum. Min and max omit one contributing evening, blank for a lone evening.

```sh
python3 -IB experiments/peak-survivor/mask.py > experiments/peak-survivor/mask.csv
```
