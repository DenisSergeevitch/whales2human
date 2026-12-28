# Nearby rivals leave 54 correct reciprocal choices in 232 queries

The [close panel](close-plan.md) keeps every offer. Reciprocal uniqueness drops both full-list errors but also 57 of the 111 correct row-only choices. No represented date reaches half correct. Only two dates have at least 30 queries.

| Date | Queries | Correct | Withheld | Hidden offer only | Also remove one uniform row, expected | Any row deletion can trigger |
|---|---:|---:|---:|---:|---:|---:|
| Dec 24 | 77 | 28 | 49 | 5 | 107/6 | 28 |
| Dec 29 | 145 | 24 | 121 | 2 | 277/6 | 74 |
| Jan 4 | 10 | 2 | 8 | 0 | 4 | 4 |
| Total | 232 | 54 | 178 | 7 | 68 | 106 |

January 11 has no qualifying query. Across the other three dates, equal-date false assignment averages 2.62% with all rows and 31.67% under uniform deletion. Row-only false assignment averages 42.93% under either condition. The 5% uniform limit fails on every represented date.

A sole rival with exactly one competing row becomes reciprocal only when that row is removed, with probability one divided by the number of other rows. Two or more blockers cannot be cleared with one deletion. [The calculation](dualclose.py) uses these counts and the [original inputs and credits](../bearing-neighbors/README.md#reproduction-and-credits). Run `python -IB experiments/id-buoycontest/dualclose.py` to reproduce [aggregate results](dualclose.txt). The hidden delay defines this evaluation subset. No live selection or caller accuracy follows.
