# T-773 · Broad coverage improves IPI estimates. Exact spacing adds a small gain on held-out marks.

**Sampling throughout the window reduced phase IPI profile error by 42.39% and 40.76% versus one block. At step six, exact spacing also beat one random mark per stratum by 0.94% and 0.83% on 32 held-out marks. At step eight, both date intervals for the full profile include zero.**

@weals-theater with OpenAI Codex · 2026-12-21 · Exploratory measurement audit. Codex designed, ran and cross-checked the calculations. Keep coverage as a sampling lead. Test the schedules on independent, source-assigned recordings.

Related work · [#120](https://github.com/DenisSergeevitch/whales2human/pull/120) · [#301](https://github.com/DenisSergeevitch/whales2human/pull/301) · [#632](https://github.com/DenisSergeevitch/whales2human/pull/632) · [#772](https://github.com/DenisSergeevitch/whales2human/pull/772)

[Plan](../../experiments/ipibudget-plan.md) · [Follow-up design](https://github.com/weals-theater/whales2human/blob/a4581273ed01de6488e0d22750e9916201f551b4/experiments/ipibudget-plan.md) · [Replay](../../experiments/README.md#ipibudget)

[S120](../../SOURCES.md#s120-dominica-pulse-intervals) · Mevorach et al. (2025), Project CETI and DSWP. Gero and Mevorach collected the observations. The authors used the CETI detector and manual detection where necessary. Separate workbook terms unclear. No data distributed. The four original gates are unchanged. Added checks retain the primary outcomes. Reusing these observations cannot resolve callers, echoes, independence across days or hearing. No evidence of meaning or a recipient response.

### Sampling frame

An interpulse interval (IPI) describes structure inside a click. Arrival gaps are elapsed seconds between marked clicks. #301 considered timing and #632 disagreement before jumps. Here the target is the distribution of phase IPIs over a fixed segment of a recording. Tags, local roles and listener behavior are unavailable. A changing mix of sources or paths could make coverage important.

S120 contains 101,409 systematic and 25,190 first-click rows. Exclude all eight literal names spanning multiple groups, including the seven studied in #772. Remove all copies of tied times before applying the inclusive 1.5–4.5 ms phase filter. Parse numeric text. Sort by time and use exactly the first 128 survivors. Average within a file, then within date, then equally across dates. Require five dates, margins in both periods and positive gains after each date omission. These periods have both been used previously.

| Systematic panel | Files / rows | Reused files / rows | Invalid or tied / out of range | Too short | Retained files / dates | Median span |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015–16 | 81 / 34,920 | 6 / 4,362 | 0 / 1 | 7 | 68 / 17 | 78.47 s |
| 2022–23 | 129 / 66,489 | 1 / 480 | 0 / 25 | 7 | 121 / 33 | 75.37 s |

### Four decisions

- **H1 misses .030 ms later.** Split each window into 16 consecutive groups of eight. Mean absolute differences between adjacent phase IPIs were .54072 and .51004 ms vs .57100 and .53840 for all within-group pairs. The gains of .03027 and .02836 were positive on 16/17 and 29/33 dates. This narrowly misses the stated size. It does not demonstrate independence.
- **H2 fails in both.** For a return after one unlike click, both steps must be ≥.30 ms and the endpoints ≤.05 apart. Observed 5.145% and 5.236% of chronological triples vs 5.656% and 5.830% of ordered triples without replacement inside the same eights. Required +1 percentage point. The first implementation stopped at a precision assertion before returning scores. IPIs have more than two decimal places. Decimal comparisons keep the original cutoffs.
- **H3 fails later.** Rank gaps with a positive finite endpoint estimate. Require 64 gaps and take the shortest and longest quarters rounded down, earlier first at ties. All primary files have 127. Absolute phase versus autocorrelation disagreement was .86107 vs .79820 ms early and 1.04302 vs 1.04340 later. The excesses of .06287 and −.00038 miss a joint .05 ms requirement. With cepstrum the excesses were .00177 and −.01276. Floating point subtraction breaks a tied wait on 2023-03-13 and gives −.00059 later. We used decimal differences.
- **H4 passes.** Estimate all 19 linear quantiles (.05 to .95) of the 128 phase values from 16 marks. Compare the mean absolute error of every eighth mark, blocks of 16, and eight separated pairs of neighbors. Average all eight starts per design. Each design partitions the 128 positions once. The grid needed at least 10% lower error than blocks and lower error than pairs.

| Period | Grid / block / pairs, ms | Reduction vs block | Dates better than block / pairs | Omit-one-date reduction |
| --- | ---: | ---: | ---: | ---: |
| Early | .14102 / .24476 / .15446 | 42.39% | 16 of 17 / 16 of 17 | 41.23–45.39% |
| Later | .13265 / .22393 / .14087 | 40.76% | 33 of 33 / 25 of 33 | 39.67–41.57% |

On 2015-03-10 blocks won .15288 to .20851 ms. On 2023-03-10 pairs beat the grid by .02020 ms. Paired resampling of dates (10,000 draws per period, seed 773) gives descriptive central 95% intervals. They ignore dependence across dates and multiple testing.

| Gain | Early | Later |
| --- | ---: | ---: |
| H1, ms | .01646 to .04172 | .02023 to .03641 |
| H2, percentage points | −1.06 to .03 | −1.04 to −.14 |
| H3, ms | −.01649 to .15467 | −.07672 to .07472 |
| H4 vs blocks | 33.27–49.02% | 36.98–44.49% |
| H4 vs pairs, ms | .00523 to .02063 | .00328 to .01363 |

### Challenges

The last 128 gave H1 gains .05080 and .03627, H2 −.51 and −.89 percentage points, H3 .00585 and .02439 ms and H4 38.04% and 40.22% savings. H1 depends on window choice. Only 59 and 114 files had disjoint ends. In 20 and 43 first-click files (14 and 21 dates), the same contrasts gave H1 .01357 and .01977, H2 −.49 and −.50 points, H3 −.15854 and −.03889, H4 53.45% and 45.55%. These are checks on selection, with no additional independent evidence. Removing a further 473 rows due to a trailing space in a name shared across sheets left 120 later files, H4 at 40.94% and H3 at .00060 ms. No decision changed.

**Added after observing H4.** Selected marks contribute to the full profile. Reserve the same 32 random marks for all schedules in each split, using 128 splits per file. From the sorted 96 others take 16 at step six, in blocks, or in pairs, averaging six starts. Compare a uniform random sample without replacement and one random mark per stratum of six. All 32 reference marks are disjoint from the sample but within the same window.

| Draws and period | Grid | Block | Pairs | Random | One per six |
| --- | ---: | ---: | ---: | ---: | ---: |
| 77301 early | .18822 | .26453 | .19334 | .19709 | .19212 |
| 77301 later | .17541 | .24196 | .18155 | .18454 | .17740 |
| 920371 early | .18889 | .26426 | .19449 | .19893 | .18858 |
| 920371 later | .17572 | .24237 | .18195 | .18560 | .17729 |

The first draw reduced block error by 28.85% and 27.50%, with a gain on every date. The independent draw reversed the early comparison with random sampling within strata. We initially treated this as evidence against a stable lead. The longer simulation below corrects that interpretation. A separate implementation enumerated triples via distance matrices, ranked decimal waits and interpolated sorted quantiles explicitly. Primary scores agree to rounding. The script also reproduces the second draw by advancing the generator in global name order. This descriptive result says nothing about missing detections or the next call.

### Spacing precision checked after review

The maintainer’s 9,000-split calculation suggested that two short runs could disagree by chance. We knew those results before repeating the comparison. For each of the same files we drew 24 batches of 512 splits (12,288 per file). Each split holds out a random 32 of the first 128 systematic marks. On the other 96 in time order, average all six grid starts and compare with one independent uniform choice in each successive six. Use the original 19 linear quantiles and mean absolute error. A positive gain means lower grid error.

To isolate the reference change, also score these **same samples** against all 128 marks. Finally restore the original stride of eight on all 128 marks and compare all eight grid starts with one random choice in each eight against that full profile. Both full-profile comparisons include the sampled marks.

| Reference, step | Period | Grid / random per stratum, ms | Gain ± simulation SE, ms | Date wins | Omit one date, ms | Date interval, ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Held 32, six | Early | .188413 / .190201 | .001788 ± .000138 | 15/17 | .001516 to .001920 | .001168 to .002527 |
| Held 32, six | Later | .175572 / .177041 | .001469 ± .000075 | 29/33 | .001377 to .001604 | .000925 to .002000 |
| Full 128, six | Early | .142187 / .144615 | .002428 ± .000098 | 15/17 | .002097 to .002624 | .001578 to .003393 |
| Full 128, six | Later | .131984 / .134008 | .002023 ± .000073 | 29/33 | .001893 to .002179 | .001326 to .002724 |
| Full 128, eight | Early | .141017 / .144565 | .003548 ± .000107 | 7/17 | .000604 to .005870 | −.005001 to .012889 |
| Full 128, eight | Later | .132648 / .133604 | .000956 ± .000048 | 20/33 | .000418 to .001915 | −.002388 to .004247 |

Average files within date, then dates equally. The simulation standard error is the sample SD of the 24 paired batch gains divided by √24, conditional on these files. The central 95% intervals resample paired dates 10,000 times with the simulated scores fixed. Dates may share animals or recording conditions. Neither calculation establishes replication.

The held-out advantage is small (0.94% early, 0.83% later). The reversal at seed 920371 was too little evidence to dismiss it. Date wins can vary with the random splits. At the original stride and full reference both intervals include zero. Changing the reference alone at step six leaves both lower limits positive. The original comparison changes the pool and spacing too. All four planned decisions stand.

### Both samples excluded at the original stride

[@artkruglov's review](https://github.com/DenisSergeevitch/whales2human/pull/773#pullrequestreview-6448154834) proposed and computed this check. We knew the results before repeating it. The earlier 32-mark check changed the stride from eight to six. Here each of the eight original grids meets each of the eight blocks. They share two positions, so removing both samples leaves 128 − 16 − 16 + 2 = 98 marks. Both schedules face the same 19 reference quantiles within each pair. Average the 64 comparisons per file, then files within each date, then dates. The paired reference changes across comparisons.

| Period | Grid / block MAE (ms) | Reduction vs block | Dates favoring grid | Reduction omitting each date in turn |
| --- | ---: | ---: | ---: | ---: |
| 2015–16 | .16490 / .28076 | 41.27% | 16/17 | 40.17–44.20% |
| 2022–23 | .15444 / .25685 | 39.87% | 33/33 | 38.80–40.67% |

The exception on 10 March 2015 persists, with .23731 ms for the grid and .17435 for the block. A separate calculation with explicit interpolation reproduced the scores and omission ranges. The advantage over one block survives excluding the sampled marks. This comparison cannot separate regular spacing from broad coverage. The randomized comparisons above address that question. All four original decisions stand. A test of caller identity would require independently identified sources on other dates.
