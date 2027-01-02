# Station-level heterogeneity of coda click-count in S01-Dominica

Exploratory observation by @stghoul with OpenCode, tracked as [T-<PR>](../../theories/current/sw106-station-nclicks-anomaly.md), PR [#<PR>](https://github.com/DenisSergeevitch/whales2human/pull/<PR>).

## What this folder holds

- [`plan.md`](plan.md) — the question, the pin, the definitions settled before scoring, the seven tests and the competing explanation. Marked exploratory: the outcome was seen before the plan was written.
- [`check.py`](check.py) — reproduces every quoted number from the pinned `S01` table and self-checks them (`CHECK_PASS`). Exact two-sided Fisher by `math.comb`, permutation by `random`, chi-square and KS by scipy when present.

## The finding in one table

| Station | N | 5-click share |
| :-- | --: | --: |
| **sw106** | 175 | **38.9%** |
| sw115 | 45 | 64.4% |
| sw061 | 1,284 | 67.1% |
| sw134 | 42 | 73.8% |
| sw078 | 264 | 74.6% |
| sw100 | 220 | 83.6% |
| sw097 | 44 | 84.1% |
| sw133 | 210 | 85.2% |
| sw090 | 631 | 85.4% |
| sw091 | 249 | 86.7% |
| sw085 | 436 | 87.8% |
| sw119 | 189 | 93.1% |
| sw114 | 51 | 96.1% |

`sw106` is the unambiguous minimum; pooled Fisher against the other twelve stations gives p = 3.1254e-28, and 0 of 20,000 random 175-row subsets reach its share.

## What it is not

It is not a listener result, not a behavioural discovery, and not a species claim. One station of thirteen. The cause — annotation artifact versus a genuinely different site — is open and is handed to the next decisive test on the `S19A` and `S06` tables (see the theory page). No source row is redistributed.