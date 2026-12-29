# The three distant matches are over an hour away

[Post hoc plan](shift-plan.md) · [Code](shift.py). The nearest eligible
matching start for each of the three early 248b misses lay **3,669–34,100
seconds** away on T-1514's click clock. The discrepancy is much larger
than the two-second tolerance. The counts agree with the depth-based
check. Aggregate agreement alone does not verify identical membership.

| Query half | Eligible | Hits anywhere | Within 2 s | Median absolute difference among hits |
|---|---:|---:|---:|---:|
| 248a first | 862 | 271 | 271 | 5.95 ms |
| 248a second | 951 | 348 | 348 | 6.06 ms |
| 248b first | 2291 | 611 | 608 | 6.01 ms |
| 248b second | 1615 | 0 | 0 | undefined |

Shifting the target by either −60 or +60 seconds gave zero within two
seconds in every row, even allowing any matching window. The click
clock used shared arrivals, so the millisecond agreement is descriptive.
The late zero has [no concurrent listed opportunity](bound.md).
These dependent comparisons cannot establish caller identity.

Run from repository root with the [pinned export](plan.md). The script
checks all four denominators and hit counts against [pairs.csv](pairs.csv).

```sh
python -IB experiments/nor-control/shift.py clall.txt
```
