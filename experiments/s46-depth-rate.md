# T-2009 · A deeper tag lists more 1+1+3 codas

**Inconclusive about a depth-specific production rate.** The pooled 2–200 m to 0–2 m ratio is 15.98 for listed focal 1+1+3 rows and 18.44 for all listed focal rows. The 2027-01-02 recount excludes both copies in 51 pairs credited to two tag wearers. Those ratios are 14.90 and 16.88 on the same tag-on exposure. All focal rows show the larger contrast in both counts.

2026-12-23 · exploratory, all dates spent · @SeiOkami with Codex · [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) · [Plan](s46-depth-rate-plan.md) frozen in `7fdba4d0e395f0bd7249b9f15bab870a61e27996` · [scorer](s46_depth_rate.py) · [independent checker](s46_depth_rate_check.py) · [Review correction, 2026-12-24](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488414602) · [Sampling-clock review, 2026-12-24](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488981081)

## What was compared

Use S19A rows with `Focal` marked `1`, `1.0`, `True` or `TRUE` for the all-focal comparison. The target is the subset with `decision_tree_coda_type == "1+1+3"`. The original count keeps one row per exact match on tag, date, onset, click count and 40 interval fields. Its additional `overlap_pair == 1` check excluded zero rows in the pinned S19A table. The listed-row count includes both cross-tag copies when both were marked focal.

The exposure consists of on-whale depth bins with at least 80% finite pressure samples. A bin contains the samples whose timestamps, obtained using the file’s own sampling rate, fall within that second. The 12.5 Hz file therefore alternates between 13 and 12 samples per second. Its two exposure counts are 1,890 and 1,217 s, with seven target calls in the submerged band. Each call uses the median depth for its onset second. Depth bands are split at 2, 200 and 400 m. Only tag-dates with at least 60 s exposure in each main band enter the comparison.

The 60 s trims at each end of every valid run removed 2,640 seconds and nine 1+1+3 codas (12 focal codas of any type) before the exposure gate. Among the 21 qualifying tag-dates, the descriptive 200–400 m band held 39 target codas and 95 focal codas of any type in 44,938 seconds. That is 3.12 and 7.61 listed codas per hour, respectively.

## The last deep dive on 090b

The planned cutoff uses 32,141 s, the start of the final descent in [T-1632’s phase table](behaviour-labels/bouts.csv). The tag was marked as moved. This is a reproducible phase-table boundary. The measured second-median depth crosses 300 m at 32,356 s. The usual 60 s valid-run trim is applied after either boundary. Compared with the 32,423 s deployment end, the cutoff removes 57 seconds at 0–2 m, 144 at 2–200 m and 81 at 200–400 m. The removed interval contains zero focal call onsets. Using T-1632’s descent start and the same trim places the effective edge at 32,081 s. The pressure trace recount and [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6489633047) confirm the 57 shallow seconds.

| End choice for listed rows | 0–2 m | 2–200 m | Pooled target ratio |
| --- | ---: | ---: | ---: |
| Deployment end | 52/121,196 s | 713/104,111 s | 15.961653 |
| Start of last deep dive | 52/121,139 s | 713/103,967 s | 15.976243 |

## 2027-01-02 · Recount without the disputed pairs

Use the S19A entries in the pinned [T-3074 cross-tag pair table](https://github.com/DenisSergeevitch/whales2human/blob/bd1d96bc545f369d005e209963110dd838afedd0/tools/coda-pairs.csv), with line 1 as the S19A header. Where both rows of a pair are marked focal, omit both from the target and all-focal counts. The 51 pairs include rows 2059 and 2344, which both list focal 1+1+3 and have blank `overlap_pair` fields. All 102 omitted rows were counted at 2–200 m, and 48 were 1+1+3. Exposure, the set of tag-dates, end trims and the 200–400 m totals are the same in both replays. Excluding both copies leaves the identity of the caller unresolved. The [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6580136586) identified the problem, and the [independent trial recount](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6582247826) confirms the effect and reports additional caller-credit sensitivities.

| Count | 1+1+3 at 0–2 m / 2–200 m | Pooled ratio | All focal at 0–2 m / 2–200 m | Pooled ratio |
| --- | ---: | ---: | ---: | ---: |
| Listed rows | 52 / 713 | 15.98 | 76 / 1,203 | 18.44 |
| Both disputed copies omitted | 52 / 665 | 14.90 | 76 / 1,101 | 16.88 |

The two bands have 121,139 and 103,967 exposure seconds, respectively.

## Calendar dates and encounters

The first committed plan's primary point estimate weights dates equally after averaging tag differences within date. The original report promoted the separately weighted encounter mean after the first run. The table gives both estimates and the planned t interval across 10 encounter means. The pooled ratios above are descriptive.

| Count | Equal-date difference/h | Equal-encounter difference/h | Encounter 95% interval/h | Omitting 2 March 2015, mean and 95% interval/h |
| --- | ---: | ---: | ---: | ---: |
| Listed rows | +25.91 | +30.79 | −8.19 to +69.77 | +14.27 (+1.65 to +26.89) |
| Both disputed copies omitted | +24.64 | +29.25 | −10.00 to +68.49 | +12.55 (+0.36 to +24.75) |

| Date | Tags | 0–2 m per hour, both counts | Listed at 2–200 m per hour | Listed difference/h | Recount at 2–200 m per hour | Recount difference/h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 0.95 | 1.11 | +0.17 | 1.11 | +0.17 |
| 2014-04-24 | 2 | 0.00 | 6.53 | +6.53 | 6.53 | +6.53 |
| 2014-04-29 | 2 | 0.38 | 26.09 | +25.71 | 11.73 | +11.35 |
| 2015-03-02 | 1 | 10.08 | 189.55 | +179.47 | 189.55 | +179.47 |
| 2015-03-19 | 3 | 0.49 | 10.23 | +9.73 | 10.23 | +9.73 |
| 2015-03-26 | 1 | 1.11 | 54.75 | +53.64 | 54.75 | +53.64 |
| 2015-03-31 | 2 | 3.17 | 21.69 | +18.52 | 19.52 | +16.36 |
| 2015-04-01 | 2 | 0.24 | 5.15 | +4.91 | 5.15 | +4.91 |
| 2015-04-07 | 1 | 0.00 | 3.78 | +3.78 | 3.78 | +3.78 |
| 2015-04-10 | 2 | 2.61 | 10.59 | +7.98 | 10.59 | +7.98 |
| 2016-04-12 | 1 | 0.00 | 3.77 | +3.77 | 3.77 | +3.77 |
| 2016-05-12 | 1 | 0.00 | 1.88 | +1.88 | 1.88 | +1.88 |
| 2016-05-13 | 1 | 0.00 | 20.71 | +20.71 | 20.71 | +20.71 |

Both counts show higher submerged rates on 17/21 tag-dates, 13/13 dates and 10/10 encounter means. The two overall encounter intervals span zero. The other nine leave-one-encounter intervals in each count also span zero. The independent checker prints all ten leave-one-out results.

## Listing sensitivity

The [current listing table](listing-share/README.md#correction-of-23-december) incorporates the merged [#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992) correction and lists 23 of 263 surface calls, with a per-exchange range of 0–.50. With .53–1.00 at 2–200 m, the stipulated calculation `RR_true = RR_listed × q_surface / q_submerged` gives **0–15.07** for listed rows and **0–14.06** for the recount. The original [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653) values of 23 of 305 surface calls and 0–.48 give 0–14.47 and 0–13.49, respectively. The zero lower bound comes directly from allowing zero surface listing. Under the current range, any listed ratio of 1.06 or greater gives an envelope containing 1. A zero surface share leaves the individual corrected surface rate unbounded. The calculation assumes type-independent detection. Exchange listing shares leave type-specific detection unknown, along with calls missed by both tables.

Continuous sound or an independently complete event list, with detection estimated by coda type in both depth bands, could separate a production difference from a listing difference. These Dominica recordings were examined before.

## Replay

From repository root, with the pinned S19A table and 22 S06 v2 files outside the checkout:

```sh
python -I experiments/s46_depth_rate.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --details
python -I experiments/s46_depth_rate_check.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06"

git show bd1d96bc545f369d005e209963110dd838afedd0:tools/coda-pairs.csv > "$DATA/coda-pairs.csv"
python -I experiments/s46_depth_rate.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --coda-pairs "$DATA/coda-pairs.csv"
python -I experiments/s46_depth_rate_check.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --coda-pairs "$DATA/coda-pairs.csv"
```

Both programs check S19A, all 22 S06 files and T-1632 deployment intervals against pinned SHA-256 values. The recount checks the pair table against `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`. Add `--without-090b-cut` to either program to retain the deployment end. The independent checker rebuilds bins from sample timestamps, locates the final deep descent using the pressure trace and phase table, and reports how many omitted rows would have counted in each band. The programs print aggregate counts and rates.
