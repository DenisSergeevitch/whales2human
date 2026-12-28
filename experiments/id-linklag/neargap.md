# Does a wider start window admit substitutes?

Across all six windows the four-mark check admitted **zero nonreference offers**, even after hiding the listed partner. Widening the window from 100 to 1000 ms increased timing competition from 33 to 149 queries on A and from 33 to 150 on B. The four-mark rule still recovered 331 of 366 references in each direction and abstained on 35.

| Window (ms) | Timing rivals A / B | Timing correct A / B | Four-mark correct A / B | Four-mark correct among rival queries A / B |
|---:|---:|---:|---:|---:|
| 10 | 0 / 1 | 291 / 290 | 266 / 266 | 0 / 1 |
| 50 | 6 / 6 | 359 / 359 | 330 / 330 | 4 / 5 |
| 100 | 33 / 33 | 333 / 333 | 331 / 331 | 27 / 26 |
| 250 | 72 / 72 | 294 / 294 | 331 / 331 | 60 / 60 |
| 500 | 98 / 99 | 268 / 267 | 331 / 331 | 79 / 80 |
| 1000 | 149 / 150 | 217 / 216 | 331 / 331 | 126 / 127 |

Each timing rival was the only alternative, so the first count column also gives timing-only substitutions after removal. Neither selector issued another offer on intact lists. The two narrowest screens had fewer than 20 competing queries per direction. At the [primary 100 ms](near-plan.md), B recovered 26/33 (78.8%) among competing queries, below 80%. Wider windows change this denominator and cannot rescue that criterion.

The independent candidate scan reproduced all [100 ms counts](near.txt). The grid reuses the same queries and two encounters. These artificial deletions cannot establish safety for natural gaps or identify a source.

[Plan](neargap-plan.md) · [Code](neargap.py) · [Date counts](neargap.csv). Run `python3 -IB experiments/id-linklag/neargap.py "$S01"` using the [parent inputs](../coda-sequence-links/README.md). Subset rivals uses timing before shape filtering. The rivals and multiple columns count queries after each method's filters.
