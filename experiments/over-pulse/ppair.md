# Fourteen agreeing gap decisions represent seven pairs

All seven shortest-gap pairs passed in both directions. **Five of seven** were exact at both ends, below the [planned](ppair-plan.md) 90%. Two pairs gave the same proposed partition but disagreed in correctness relative to their own annotations, one on each represented date. On sw091 four of five pairs were exact at both ends. On sw119 one of two was.

| Rule and check | Exact / directed | Reciprocal | One-way | Both exact | One exact | Both wrong |
|---|---:|---:|---:|---:|---:|---:|
| Gap, both issue | 13/15 | 7 | 1 | 5 | 3 | 0 |
| Gap, agree | 12/14 | 7 | 0 | 5 | 2 | 0 |
| Timing, both issue | 15/21 | 10 | 1 | 6 | 3 | 2 |
| Timing, agree | 14/20 | 10 | 0 | 6 | 2 | 2 |
| Pulse, both issue | 4/12 | 6 | 0 | 2 | 0 | 4 |
| Pulse, agree | 4/4 | 2 | 0 | 2 | 0 | 0 |

For gap and timing, agreement removed a one-way edge with one wrong endpoint. Only its correct endpoint had qualified as a source, so no wrong directed decision disappeared. For pulse, 12 additional time-supported edges had a silent peer. The four exact pulse decisions after agreement represent just two pairs.

Run `python3 -IB experiments/over-pulse/ppair.py PATH_TO_RETAGGED_CSV`. The [counts](ppair.csv) use all 670 held views and the [nominal peer rules](peer-plan.md). The lag check clips each group's residual midrange to the allowed interval in doubled microseconds. All 45 directed summaries matched the main calculation. Within each check no two distinct edges shared an endpoint. This does not establish independent recordings or source identities. See [S19A credits](../../SOURCES.md#s19a-retagged-deployment).
