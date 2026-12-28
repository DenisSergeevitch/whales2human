# A close rival often becomes the only remaining match

[Plan](close-plan.md) · [Per-date counts](close.csv) · [S09 reconstruction and credit to @eugeneasib](../bearing-neighbors/README.md)

A rival delay within 30 ms occurred in 232/825 queries (28.1%). The full offer list remained in play. With the designated track present, the expanded grid made 111 correct and two wrong assignments, abstaining 119 times. Removing it yielded **108/232 unique substitutes** (46.6%), up from 152/825 (18.4%) on the full panel. Of the 108, 106 emerged from previously ambiguous cases. A rival that passed alongside the designated offer became unique after deletion.

| Date in chronological order | Close / all | Correct | Wrong | Abstain | Unique after removal |
|---|---:|---:|---:|---:|---:|
| 1 | 77/231 | 40 | 2 | 35 | 28 |
| 2 | 145/537 | 65 | 0 | 80 | 76 |
| 3 | 10/39 | 6 | 0 | 4 | 4 |
| 4 | 0/18 | — | — | — | — |

Across the three represented dates equally weighted, grid coverage was 53.1%, correct per query 52.3% and substitutions 42.9%. Triangle bounds gave 18.6%, 17.7% and 54.3% respectively. The correct-rate gain remained 33.2–36.8 percentage points after dropping each date. Only two dates have 30 close queries, the second misses 50% correct, and every represented date exceeds 5% substitutions. The challenge fails.

All unfiltered counts agree with the [parent result](result.txt) by date. This diagnostic uses the omitted value for stratification, reuses marks across omissions and aligns arrivals synthetically. It cannot establish source identity or estimate a field error rate.

Run from repository root with Python and NumPy. Equal-date summaries go to standard error.

```sh
python3 -IB experiments/id-buoycontest/close.py > experiments/id-buoycontest/close.csv
```
