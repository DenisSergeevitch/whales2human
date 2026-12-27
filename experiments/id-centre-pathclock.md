# Only one of six separations survives doubled budgets and every one-click deletion

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-centre-pathclock-plan.md) · [Code](id-centre-pathclock.py) · [Thresholds](id-centre-pathclock.csv) · [Dates](id-centre-pathclock.dates.csv)

**The prediction failed outside March 31.** Of the [six mask-stable separations](id-centre-pathmask.md), the April 29 comparison still fails a common path after doubling both allowances. Two of its eight possible single deletions restore a fit. The sole comparison resisting every deletion at both doubled allowances is March 31, lines 2180/2467 against 2181/2468.

| Rate limit (ms/s) | Per-mark budget (ms) | Conflicts | Survive every deletion | Outside March 31 | Outside, survive every deletion |
|---:|---:|---:|---:|---:|---:|
| 6 | 0.5 | 6/6 | 5/6 | 3/3 | 2/3 |
| 6 | 1 | 2/6 | 2/6 | 1/3 | 1/3 |
| 12 | 0.5 | 4/6 | 4/6 | 1/3 | 1/3 |
| 12 | 1 | 2/6 | 1/6 | 1/3 | 0/3 |

## Minimum allowance for one common path

Each cell gives the original threshold followed by the smallest threshold over single deletions. The two columns hold different quantities fixed and can attain their minima on different deletions. Line numbers identify the left link. The [CSV](id-centre-pathclock.csv) includes both links.

| Date | Left | Error at 6 ms/s (ms) | Rate at 0.5 ms (ms/s) |
|---|---|---:|---:|
| 2014-04-29 | 3544/3638 | 1.102567 → 1.054144 | 69.308 → 64.945 |
| 2015-03-19 | 1368/1483 | 0.501899 → 0.029230 | 6.343 → 0 |
| 2015-03-31 | 2100/2385 | 0.900159 → 0.809248 | 54.221 → 24.253 |
| 2015-03-31 | 2168/2455 | 0.569246 → 0.539900 | 27.247 → 20.421 |
| 2015-03-31 | 2180/2467 | 1.077925 → 1.064886 | 119.689 → 73.097 |
| 2015-04-01 | 2633/2724 | 0.678828 → 0.526490 | 10.926 → 6.429 |

The March 19 threshold is just 0.001899475 ms above the assumed uncertainty. Numerical precision here describes the worksheet calculation only. We have no estimate of true arrival error or drift.

## Definition and checks

Reconstruct the six-way intersection under collision masks off, 1 and 2 ms and minima of one and three matches. Use original 1 ms primary matches on both links, without free realignment. Drop both clock readings of one matched click at a time without rematching or changing eligibility. Include all within-link and cross-link constraints. This is a local two-link test, distinct from [#3335 whole-bout path limits](https://github.com/DenisSergeevitch/whales2human/pull/3335).

For absolute midpoint difference T in seconds and absolute lag difference Y in ms, maximize max(0,Y−6T)/4 across pairs to get critical per-mark error. Maximize max(0,Y−2)/T for critical rate. A zero T with Y above 2 or a required rate above 2,000 ms/s would exceed this model. Neither occurred. Equality permits a fit. Exact rational arithmetic checks each limiting constraint and tests the #3335 cone envelope at all midpoints before rounding. Doubling both budgets is evaluated jointly.

The selected comparisons reuse recordings, including three on March 31. Clock behavior, propagation and correspondence uncertainty remain unresolved. No caller counts or identity follow.

Run `python3 -IB experiments/id-centre-pathclock.py ../inputs` using [the #3335 inputs](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) at S19A/retagged.csv and coda-pairs-62225543.csv under that directory. Standard library only, input hashes verified.
