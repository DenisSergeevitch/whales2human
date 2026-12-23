# T-2009 · A deeper tag lists more 1+1+3 codas

**Inconclusive about a depth-specific production rate.** The listed 1+1+3 rate was 15.96 times as high at 2–200 m as at 0–2 m (713/104,162 s versus 52/121,277 s). Across the same exposure, all focal codas showed a larger pooled ratio of 18.43 (1,203 versus 76). The observed depth association therefore extends to overall listed calling.

2026-12-23 · exploratory, all dates spent · @SeiOkami with Codex · [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) · [Plan](s46-depth-rate-plan.md) frozen in `7fdba4d0e395f0bd7249b9f15bab870a61e27996` · [scorer](s46_depth_rate.py) · [independent checker](s46_depth_rate_check.py) · [Review correction, 2026-12-24](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488414602)

## What was compared

Use focal S19A `decision_tree_coda_type == "1+1+3"` rows as the target, applying the same duplicate and dual-wearer filters to all focal rows for the comparison. The exposure consists of on-whale depth bins with at least 80% finite pressure samples, using the original `round(fs)` samples per bin. The 12.5 Hz file uses 12 samples per nominal second in this implementation. Depth bands are split at 2, 200 and 400 m. Only tag-dates with at least 60 s exposure in each main band enter the comparison.

The 60 s trims at each end of every valid run removed 2,640 seconds and nine 1+1+3 codas (12 focal codas of any type) before the exposure gate. Among the 21 qualifying tag-dates, the descriptive 200–400 m band held 39 target codas and 95 focal codas of any type in 45,072 seconds. That is 3.12 and 7.59 listed codas per hour, respectively. The analysis uses the T-1632 deployment end of 32,423 s for 090b plus the standard end trim. It did not implement the planned additional cut beginning at the last deep dive. This replay leaves that sensitivity unresolved.

## Calendar dates and encounters

The first committed plan's primary point estimate weights dates equally after averaging tag differences within date. It is **+25.84 listed 1+1+3 codas/hour**. The original report promoted the equal-encounter estimate after the first run. That separately weighted estimate is **+30.75/h**. The planned t interval across 10 encounter means is **−8.24 to +69.74/h**, which crosses zero. The pooled ratio above is descriptive.

| Date | Tags | 0–2 m per hour | 2–200 m per hour | Difference per hour |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 0.95 | 1.11 | +0.17 |
| 2014-04-24 | 2 | 0.00 | 6.53 | +6.53 |
| 2014-04-29 | 2 | 0.38 | 26.09 | +25.71 |
| 2015-03-02 | 1 | 10.08 | 189.55 | +179.47 |
| 2015-03-19 | 3 | 0.49 | 10.23 | +9.73 |
| 2015-03-26 | 1 | 1.11 | 54.75 | +53.64 |
| 2015-03-31 | 2 | 3.14 | 21.66 | +18.52 |
| 2015-04-01 | 2 | 0.24 | 5.15 | +4.91 |
| 2015-04-07 | 1 | 0.00 | 3.78 | +3.78 |
| 2015-04-10 | 2 | 2.61 | 10.59 | +7.98 |
| 2016-04-12 | 1 | 0.00 | 3.77 | +3.77 |
| 2016-05-12 | 1 | 0.00 | 1.88 | +1.88 |
| 2016-05-13 | 1 | 0.00 | 19.87 | +19.87 |

The submerged rate was higher on 17/21 tag-dates and 13/13 calendar dates. Leaving out the 2 March 2015 encounter gives +14.22/h (95% interval +1.60 to +26.85). All other leave-one-encounter intervals include zero. The independent checker prints all ten values.

## Listing sensitivity

The merged [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653) lists 23 of 305 surface calls and gives a surface per-exchange range of 0–.48. [#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992) proposes 23 of 263 and a range of 0–.50. With .53–1.00 in the 2–200 m band and the stipulated type-independent calculation `RR_true = RR_listed × q_surface / q_submerged`, these give 0–14.46 and 0–15.06, respectively. Both include 1. A zero surface share leaves the individual corrected surface rate unbounded. Exchange listing shares cannot identify per-coda or type-specific detection, and calls missed by both tables are invisible.

Continuous sound or an independently complete event list, with detection estimated by coda type in both depth bands, could separate a production difference from a listing difference. These Dominica recordings were examined before.

## Replay

From repository root, with the pinned S19A table and 22 S06 v2 files outside the checkout:

```sh
python -I experiments/s46_depth_rate.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --details
python -I experiments/s46_depth_rate_check.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06"
```

Both programs check S19A, all 22 S06 files, and T-1632 deployment intervals against pinned SHA-256 values. They print aggregate counts and rates only; no raw audio, sensor traces, or source rows are included.
