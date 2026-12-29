# A matrix check of competing delays

[Plan](id-landprove-plan.md) · [Code](id_landprove.py) · [Exchange design](id-landexchange-plan.md)

For each ordered choice of a candidate and a rival, count later arrival pairs at the candidate's lag and then at the rival's lag on the **same candidate**. Each pass requires six matches. The checker used [the frozen roster](id-landfork.md), reconstructed axes and assignments, verified the original medians and counts, and evaluated every matrix cell independently of the exchange implementation.

| Panel | Days | Queries | Ordered pairs | Own only | Rival only | Both | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 8 | 71 | 154 | 112 | 0 | 7 | 35 |
| Six or more marks per axis | 8 | 60 | 132 | 109 | 0 | 7 | 16 |
| Also >30 ms apart | 6 | 52 | 110 | 94 | 0 | 2 | 14 |

Each ordered comparison has equal weight within query, each query within date, each date overall. Multiple rivals can repeat a candidate, explaining why raw counts differ from the original hypothesis totals.

| Panel | Own | Rival | Difference | Omit one date |
|---|---:|---:|---:|---:|
| All | 0.826362 | 0.023810 | 0.802553 | 0.774346–0.851727 |
| Supported | 0.900938 | 0.029554 | 0.871384 | 0.853010–0.897653 |
| Supported disjoint | 0.867130 | 0.017361 | 0.849769 | 0.830833–0.869722 |

Daily differences for 2019 follow. A dash indicates no qualifying comparison.

| UTC | All | Supported | Supported disjoint |
|---|---:|---:|---:|
| Oct 28 | 0.928571 | 0.928571 | 0.916667 |
| Oct 29 | 1 | 1 | – |
| Oct 30 | 0.458333 | 0.687500 | 0.800000 |
| Oct 31 | 0.769231 | 0.950000 | 0.944444 |
| Nov 1 | 0.800000 | 0.875000 | 0.875000 |
| Nov 2 | 0.714286 | 0.780000 | 0.812500 |
| Nov 3 | 1 | 1 | – |
| Nov 4 | 0.750000 | 0.750000 | 0.750000 |

**Within each lag**, every row and column in all 308 match matrices had at most one hit. Thinned marks are more than 120 ms apart, wider than the full 30 ms tolerance interval. The hits therefore give an ordered one-to-one count.

**Across the two lag trials**, seven of 154 comparisons shared an exact click pair. None of the 110 disjoint comparisons did. Even there, eight comparisons shared at least one AMAR384 endpoint and twelve shared at least one AMAR705 endpoint. Separate tolerances do not make the trials independent.

The disjoint comparison clears the planned support and direction tests. The evidence supports a specific timing alignment conditional on early selection. Reflection paths or related groups can retain different delays. The test cannot establish separate animals.

Follow [fork replay and credits](id-landfork.md#replay) for the same [ADEON recordings](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), then run `python3 -B experiments/id_landprove.py "$INPUTS"` to print the aggregates.
