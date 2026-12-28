# Two tracks leave no protection when the rival row disappears

[Protocol](dualcost-plan.md) · [Results by date](dualcost.csv) · [S09 input and reconstruction credits](../bearing-neighbors/README.md)

After hiding the designated offer in a two-track list, dropping the other row leaves a single cell. If that cell passes, both uniqueness checks necessarily pass. The extra check therefore prevents **zero of 50** substitutions in this challenge even though it prevents 46 when all rows remain.

| Original tracks | Queries (snapshots) | Full coverage, row → dual | Correct lost | Wrong removed | Hidden, row | Hidden, dual all rows | Hidden, dual uniform deletion |
|---|---:|---:|---:|---:|---:|---:|---:|
| Two | 336 (56) | 281 → 247 | 33 | 1 | 50 | 4 | 50 |
| Three or more | 489 (50) | 365 → 302 | 60 | 3 | 102 | 6 | 47 |

With three or more tracks, the extra check prevents 55 expected substitutions while costing 60 correct picks in the separate full-list test. The uniform error rate exceeds 5% on all four dates, ranging from 5.56% to 12.14%. Just two dates contribute at least 30 queries in this stratum. With two tracks, three dates contribute at least 30 each and the fourth has none. Uniform error exceeds 5% on two of the three. On date three both strata recover only one third correctly on full lists under dual uniqueness.

Pooled full-list results reproduce 549 correct and zero wrong dual decisions. The two hidden-offer challenges yield 10 and 97 assignments respectively. A column with one other compatible row passes exactly when that row is removed. The script checks this calculation by enumerating every deletion. Uniform counts are expectations per query summed over queries. Row-only hidden outcomes do not depend on other rows. CSV dates are chronological, with equal-date rates over represented dates only. These repeated, synthetic trials give no field prevalence or identity information.

Run from repository root with Python and NumPy.

```sh
python3 -IB experiments/id-buoycontest/dualcost.py > experiments/id-buoycontest/dualcost.csv
```
