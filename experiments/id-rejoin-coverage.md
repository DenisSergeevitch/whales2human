# The linear forecast still made more errors at matched coverage

@alitsvin with Codex · [Plan](id-rejoin-coverage-plan.md) · [Code](id-rejoin-coverage.py) · [Pooled and per-run counts](id-rejoin-coverage.csv)

## Equal coverage on the original intact fragments

In response to [@mussolene's review](https://github.com/DenisSergeevitch/whales2human/pull/3398#issuecomment-8093150638), we returned to the original 620 late queries at 1 ms. Both methods could refuse low-margin decisions. The prediction that linear extrapolation would make fewer errors failed.

| Decisions issued by each | Last delay wrong | Linear wrong | Shared queries | Both wrong |
|---|---:|---:|---:|---:|
| 496 highest margins | 24 | 30 | 447 | 12 |
| 594 highest margins | 67 | 75 | 569 | 40 |
| Same 594 queries accepted by last delay | 67 | 79 | 594 | 42 |

On those same 594 fragments the last delay alone was wrong 25 times and linear alone 37 times. On the other 26 the last delay abstained and linear was wrong nine times. Using integer ticks for the endpoint distances gave 46 versus 61 errors on the same 557 queries, with 34 shared errors. At 496 calls the integer endpoint ranking permits 15–46 errors depending on boundary ties. That comparison cannot establish an ordering.

The first table uses the [original float64 costs](id-bandnull-rejoin.md) on intact scenes. Each late fragment queries five early candidates. After refusing tied minima, rank by the second smallest squared distance minus the smallest. Lexicographic late arrival order breaks ties at the quota. At 496 calls the floating endpoint count ranges from 24 to 25, while linear stays at 30. The integer diagnostic removes floating-point tie breaking in endpoint distances. Linear predictions stay continuous.

In the table, shared means both methods issued a decision. In the CSV, neither_correct counts all queries without a correct decision from either rule, including refusals. The same-query comparison selects by endpoint availability. It does not evaluate prospective coverage. Per-run quotas are separate from the pooled ranking. The [turnover comparison](id-bandcopy-rejoinquota.md) instead searches in the opposite direction with complete late fragments and an entrant. The counts are not interchangeable.

Run `python3 -IB experiments/id-rejoin-coverage.py` with NumPy and the [generator](id-centre-rejoin.py) beside it. A separate polynomial fit reproduced the linear counts and the shared errors.
