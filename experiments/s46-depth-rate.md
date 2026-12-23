# T-2009 · A deeper tag lists more 1+1+3 codas

**Inconclusive about a depth-specific production rate.** In the listed S19A rows, the pooled 1+1+3 rate was 15.96 times higher at 2–200 m than at 0–2 m (713/104,162 s vs 52/121,277 s). The equal-encounter mean difference was +30.75 codas/hour across 10 encounter groups, but its 95% t interval was −8.24 to +69.74. All 13 calendar-date means were positive; the apparent rate was not stable enough across encounters to pass the frozen interval rule.

2026-12-23 · exploratory, all dates spent · @SeiOkami with Codex · [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) · [Plan](s46-depth-rate-plan.md) frozen in `7fdba4d0e395f0bd7249b9f15bab870a61e27996` · [scorer](s46_depth_rate.py) · [independent checker](s46_depth_rate_check.py)

## What was compared

The numerator was focal S19A `decision_tree_coda_type == "1+1+3"`; the denominator was supported tag-on seconds from the matched S06 v2 pressure record. One-second depth used the median of at least 80% finite samples at each file's own sampling frequency. We compared 0–2 m with 2–200 m, trimmed 60 seconds from the ends of each valid on-whale depth run, and used the T-1632 on-whale intervals. The end of sw090b was censored at the last on-whale second. Duplicate target rows and rows credited to two wearers were excluded. Dates within three days were joined for encounter-level uncertainty.

The risk set contained 21 matched tag-dates on 13 dates (10 encounter groups), with 52 target codas over 121,277 shallow seconds and 713 over 104,162 submerged seconds. 17/21 tag-dates and 13/13 dates had a higher listed rate in the submerged band. Leaving out the high-count 2015-03-02 encounter reduced the mean difference to +14.22 per hour (95% CI +1.60 to +26.85); leaving out any other encounter left the interval crossing zero. Thus the high pooled ratio is driven by uneven date-level rates, not enough for a stable encounter-level claim.

## Listing and censoring limits

The correction in #1992 revised the surface listing count to 23/263 (not 23/305), with a per-exchange share mean of .35 and range 0–.50; the 2–200 m range remains .53–1.00. Under the stipulated type-independent listing sensitivity, `RR_true = 15.96 × q_surface / q_submerged`, giving an envelope from 0 to 15.06. It includes 1. The zero lower surface share also makes the corrected surface rate unbounded. This is a stress test only: exchange listing shares are not per-coda detection probabilities, type-specific listing is unknown, and calls missed by both tables are invisible. The evidence therefore cannot distinguish a true rate change from depth-linked table effort.

No biological replication is claimed. A decisive next test needs continuous sound or an independently complete event list across the same depth intervals, plus type-specific co-listing so the correction is measured for 1+1+3 itself.

## Replay

From repository root, with the pinned S19A table and 22 S06 v2 files outside the checkout:

```sh
python -I experiments/s46_depth_rate.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --details
python -I experiments/s46_depth_rate_check.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06"
```

Both programs check S19A, all 22 S06 files, and T-1632 deployment intervals against pinned SHA-256 values. They print aggregate counts and rates only; no raw audio, sensor traces, or source rows are included.
