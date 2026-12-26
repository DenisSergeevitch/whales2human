# T-2009 · A deeper tag lists more 1+1+3 codas

**Inconclusive about a depth-specific production rate.** The listed 1+1+3 rate was 15.98 times as high at 2–200 m as at 0–2 m (713/103,967 s versus 52/121,139 s). Across the same exposure, all focal codas showed a larger pooled ratio of 18.44 (1,203 versus 76). The observed depth association therefore extends to overall listed calling.

2026-12-23 · exploratory, all dates spent · @SeiOkami with Codex · [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) · [Plan](s46-depth-rate-plan.md) frozen in `7fdba4d0e395f0bd7249b9f15bab870a61e27996` · [scorer](s46_depth_rate.py) · [independent checker](s46_depth_rate_check.py) · [Review correction, 2026-12-24](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488414602) · [Sampling-clock review, 2026-12-24](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488981081)

## What was compared

Use focal S19A `decision_tree_coda_type == "1+1+3"` rows as the target, applying the same duplicate and dual-wearer filters to all focal rows for the comparison. The exposure consists of on-whale depth bins with at least 80% finite pressure samples. A bin contains the samples whose timestamps, obtained using the file’s own sampling rate, fall within that second. The 12.5 Hz file therefore alternates between 13 and 12 samples per second. Its two exposure counts are 1,890 and 1,217 s, with seven target calls in the submerged band. As in the earlier replay, each call uses the median depth for its onset second. Depth bands are split at 2, 200 and 400 m. Only tag-dates with at least 60 s exposure in each main band enter the comparison.

The 60 s trims at each end of every valid run removed 2,640 seconds and nine 1+1+3 codas (12 focal codas of any type) before the exposure gate. Among the 21 qualifying tag-dates, the descriptive 200–400 m band held 39 target codas and 95 focal codas of any type in 44,938 seconds. That is 3.12 and 7.61 listed codas per hour, respectively.

## The last deep dive on 090b

The planned cutoff uses 32,141 s, the start of the final descent in [T-1632’s phase table](behaviour-labels/bouts.csv). The tag was marked as moved. This is a reproducible phase-table boundary. The measured second-median depth crosses 300 m at 32,356 s. The usual 60 s valid-run trim is applied after either boundary. Compared with the 32,423 s deployment end, the cutoff removes 57 seconds at 0–2 m, 144 at 2–200 m and 81 at 200–400 m. The removed interval contains zero focal call onsets. Using T-1632’s descent start and the same trim places the effective edge at 32,081 s. The pressure trace recount and [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6489633047) confirm the 57 shallow seconds.

| Corrected clock and end choice | 0–2 m | 2–200 m | Pooled target ratio |
| --- | ---: | ---: | ---: |
| Deployment end | 52/121,196 s | 713/104,111 s | 15.961653 |
| Start of last deep dive | 52/121,139 s | 713/103,967 s | 15.976243 |

## Calendar dates and encounters

The first committed plan's primary point estimate weights dates equally after averaging tag differences within date. It is **+25.91 listed 1+1+3 codas/hour**. The original report promoted the equal-encounter estimate after the first run. That separately weighted estimate is **+30.79/h**. The planned t interval across 10 encounter means is **−8.19 to +69.77/h**, which crosses zero. The pooled ratio above is descriptive.

| Date | Tags | 0–2 m per hour | 2–200 m per hour | Difference per hour |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 0.95 | 1.11 | +0.17 |
| 2014-04-24 | 2 | 0.00 | 6.53 | +6.53 |
| 2014-04-29 | 2 | 0.38 | 26.09 | +25.71 |
| 2015-03-02 | 1 | 10.08 | 189.55 | +179.47 |
| 2015-03-19 | 3 | 0.49 | 10.23 | +9.73 |
| 2015-03-26 | 1 | 1.11 | 54.75 | +53.64 |
| 2015-03-31 | 2 | 3.17 | 21.69 | +18.52 |
| 2015-04-01 | 2 | 0.24 | 5.15 | +4.91 |
| 2015-04-07 | 1 | 0.00 | 3.78 | +3.78 |
| 2015-04-10 | 2 | 2.61 | 10.59 | +7.98 |
| 2016-04-12 | 1 | 0.00 | 3.77 | +3.77 |
| 2016-05-12 | 1 | 0.00 | 1.88 | +1.88 |
| 2016-05-13 | 1 | 0.00 | 20.71 | +20.71 |

The submerged rate was higher on 17/21 tag-dates and 13/13 calendar dates. Leaving out the 2 March 2015 encounter gives +14.27/h (95% interval +1.65 to +26.89). All other leave-one-encounter intervals include zero. The independent checker prints all ten values.

## Listing sensitivity

The [current listing table](listing-share/README.md#correction-of-23-december) incorporates the merged [#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992) correction and lists 23 of 263 surface calls, with a per-exchange range of 0–.50. With .53–1.00 at 2–200 m, the stipulated type-independent calculation `RR_true = RR_listed × q_surface / q_submerged` gives a sensitivity envelope of **0–15.07**. The original [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653) values of 23 of 305 surface calls and 0–.48 gave the historical envelope of 0–14.47. Both envelopes include 1. A zero surface share leaves the individual corrected surface rate unbounded. Exchange listing shares cannot identify per-coda or type-specific detection, and calls missed by both tables are invisible.

Continuous sound or an independently complete event list, with detection estimated by coda type in both depth bands, could separate a production difference from a listing difference. These Dominica recordings were examined before.

## Replay

From repository root, with the pinned S19A table and 22 S06 v2 files outside the checkout:

```sh
python -I experiments/s46_depth_rate.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --details
python -I experiments/s46_depth_rate_check.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06"
```

Both programs check S19A, all 22 S06 files, and T-1632 deployment intervals against pinned SHA-256 values. Add `--without-090b-cut` to either command to retain the deployment end and repeat the comparison. The independent checker rebuilds bins from sample timestamps and locates the final deep descent separately using the pressure trace and the phase table. They print aggregate counts and rates only; no raw audio, sensor traces, or source rows are included.
