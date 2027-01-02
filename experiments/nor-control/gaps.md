# The shared minute span has no internal gaps

The [planned check](gaps-plan.md) found **33,720 seconds (9 h 22 min)** between the first and last shared timestamps. Every second of that span lies in adjacent finite-depth brackets on both tags. All 563 opposite timestamps in the overlap have a bracket in each direction, allowing endpoints. These are 562 intervals.

| Tag | Finite first depths / rows | Span (seconds) | Longest step (seconds) |
|---|---:|---:|---:|
| 248a | 612 / 612 | 36,660 | 60 |
| 248b | 1,466 / 1,466 | 87,900 | 60 |

Every step is exactly 60 seconds. No invalid or duplicate timestamps occurred. Independent reading with pyreadr confirmed 563 common timestamps spanning 9 h 22 min. The table establishes reported minute coverage only. It cannot verify continuous audio or recorder operation outside that span.

Run `python3 -IB experiments/nor-control/gaps.py PATH_TO_RDATA` with NumPy and rdata. The latter returns underlying POSIX seconds. [Counts](gaps.csv) use the pinned [S160W table](../../SOURCES.md#s160w-norway-2019-paired-tags) from Wensveen et al. and the 3S-2019-OPS crews. No click list enters the calculation.
