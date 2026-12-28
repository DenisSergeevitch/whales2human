# At 1 ms, extrapolation made more correct joins and more errors

@alitsvin with Codex · [Frozen precision challenge](id-rejoin-plan.md) · [Code](id-bandnull-rejoin.py) · [Run counts](id-bandnull-rejoin.csv) · [Timing replay](id-centre-rejoin.md)

**The 1 ms robustness prediction failed both overall and on run 3.** Across 620 late queries, linear extrapolation gained five correct joins relative to the endpoint rule but made 21 more errors. On run 3 it gained four correct joins and made six more errors. At this resolution the endpoint rule refused 26 queries overall and ten on run 3. Extrapolation answered every query.

## Planned float64 comparison

All 124 scenes retained five early and five late fragments. We cut once at clean receiver zero times below 4 s and at least 6 s, requiring four arrivals per fragment. Then we rounded each channel's individual arrival in seconds with rint(seconds × rate) / rate, ties to even. We recomputed all three relative delays by subtraction. Each late fragment independently searched all five early fragments by Euclidean distance to its first delay vector. Candidates supplied their final vector or the ordinary least squares prediction from all their early vectors at the query's first arrival time. Exact minimum ties caused refusal.

Entries give correct / wrong / refused. Changes count any decision different from its own clean result, including a different wrong target. Run 3 contributes to the overall counts.

| Grid | Endpoint, all | Linear, all | Changed endpoint / linear | Endpoint, run 3 | Linear, run 3 |
|---|---:|---:|---:|---:|---:|
| Clean | 607 / 13 / 0 | 620 / 0 / 0 | 0 / 0 | 148 / 7 / 0 | 155 / 0 / 0 |
| 1/288000 s | 608 / 12 / 0 | 620 / 0 / 0 | 1 / 0 | 148 / 7 / 0 | 155 / 0 / 0 |
| 0.1 ms | 608 / 11 / 1 | 619 / 1 / 0 | 3 / 1 | 148 / 7 / 0 | 155 / 0 / 0 |
| 0.5 ms | 581 / 31 / 8 | 590 / 30 / 0 | 36 / 30 | 145 / 7 / 3 | 150 / 5 / 0 |
| 1 ms | 527 / 67 / 26 | 532 / 88 / 0 | 92 / 88 | 126 / 19 / 10 | 130 / 25 / 0 |

## Post hoc endpoint tie diagnostic

Subtracting rounded seconds can break a tie through floating point representation. We retained the same rounded ticks and computed squared Euclidean distances with integer differences and integer sums. Every changed endpoint decision became a refusal. At 1 ms the 37 additional ties included 16 previously correct and 21 previously wrong decisions. The planned comparison still fails against this alternative. The diagnostic only checks endpoint distances.

| Grid | Integer endpoint, all | Integer endpoint, run 3 | Additional ties overall |
|---|---:|---:|---:|
| 1/288000 s | 608 / 12 / 0 | 148 / 7 / 0 | 0 |
| 0.1 ms | 606 / 11 / 3 | 147 / 7 / 1 | 2 |
| 0.5 ms | 572 / 22 / 26 | 142 / 2 / 11 | 18 |
| 1 ms | 511 / 46 / 63 | 123 / 8 / 24 | 37 |

The simulated direct times follow @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) geometry reused in [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110). Fragment grouping is supplied. Grid rounding imposes a precision limit without simulating detection errors. The shared geometry and seeds give no independent field dates, animal identities or receiver accuracy. A further test needs independently tracked physical sources and measured timing uncertainty.

Codex implemented rounding, reversed candidate order to check decisions and verified totals against all four runs. The CSV separates integer_last from the primary methods. Gained and lost refer to correct joins relative to clean. Tested on Python 3.8.1 and NumPy 1.18.4. Floating tie counts may be platform sensitive. The default [generator](id-centre-rejoin.py) is adjacent to the script. Supply a different path to that pinned file as the optional first argument.

```sh
python3 experiments/id-bandnull-rejoin.py
```
