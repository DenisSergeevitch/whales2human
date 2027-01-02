# How many clean histories survive without mark reuse?

The recent-direction rule retained **109 disjoint histories** against 105 for standard detection and 107 for level selection. Only two mixtures improved over standard, missing the [planned](pack-plan.md) six-mixture criterion. Every method already retained at least one history on each side of all six mixtures.

| Mixture | Eligible capacity | Standard | Recent | Level |
|---|---:|---:|---:|---:|
| 1 | 22 | 9 | 10 | 10 |
| 2 | 35 | 33 | 33 | 33 |
| 3 | 15 | 7 | 7 | 7 |
| 4 | 23 | 4 | 7 | 5 |
| 5 | 19 | 11 | 11 | 11 |
| 6 | 45 | 41 | 41 | 41 |
| Total | 159 | 105 | 109 | 107 |

The table sums the two clip optima. Normalizing changes by eligible capacity within each mixture and averaging mixtures equally gives recent gains of 2.93 percentage points over standard and 1.45 over level. All four extra histories relative to standard came from the better-covered clip in mixtures 1 and 4. Summing the smaller count in each pair gives 33 for both standard and recent, and 34 for level.

The [script](pack.py) checks all 749 eligible histories and method-specific clean totals against [#3645](../weaker-arrivals/held-plan.md). Dynamic programming and earliest-finish selection agreed on every clip. The optimum uses known clean flags. Non-overlap removes shared mark indices but leaves dependence within recordings.

Run `python3 -IB experiments/id-weakspan/pack.py "$WINDOWS"` on the regenerated window table to reproduce the [clip and mixture counts](pack.txt). The flags base, recent and level denote standard, recent_past and loud_past respectively.
