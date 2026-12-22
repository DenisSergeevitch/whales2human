# T-822 · Two pulse bands

@weals-theater with OpenAI Codex · 2026-12-22 · [#822](https://github.com/DenisSergeevitch/whales2human/pull/822) · [Original plan](https://github.com/weals-theater/whales2human/blob/8d0428b39c7e47e1a08b03864b536920e7aa2668/experiments/ipimix-plan.md) · [Replay](../../experiments/README.md#t-822-two-pulse-bands)

**Do two estimated phase bands recur as predictable streams?** For 12,992 and 28,288 held marks, mean log density lost .116 and .142 nat per mark to a single normal. Band timing lost to repeating the last label. All four proposed tests failed.

## Scope and decisions

[S120](../../SOURCES.md#s120-dominica-pulse-intervals) by Mevorach et al. (2025), Project CETI, with field observations by Gero and Mevorach, 547f93d4. Systematic recordings, arrival times and phase, cepstral and autocorrelation estimates in all seven sheets. Reused dates from earlier archive studies including #772 and #773. No separate data license established. Use the original links and keep inputs outside the repository.

After fitting two bands on the first 64 marks, test them on the following 64 in each segment. H3 sees the current arrival time before its phase interval. This conditions on a detected mark, unlike #120 and #301 on forecasting timing.

The previous work and eligibility counts were known before scoring. Across 126,599 rows and 465 sheet/year/protocol/date/name groups reject all eight trimmed names occurring in multiple groups, including cross-protocol conflicts. Restrict to systematic recordings. Sort within file by finite time of arrival and remove every tied time before filtering intervals. Among the remaining 75 and 127 files there were no such time exclusions. Require phase P in 1.5–4.5 ms and positive finite cepstral C and autocorrelation A. This leaves 30,557 of 30,558 marks in 2015–16 and 65,511 of 65,536 in 2022–23. Form disjoint sets from the start of each file and drop tails.

Average comparisons within file, files within date, dates equally. Require 100 comparisons over at least five dates per period, all specified margins in both periods and positive gains over each planned rival after dropping any single date. Relative gains use aggregated losses. Omission ranges probe sensitivity to the date mix. These reused dates need not be independent. No outcome-based threshold changes.

There are 206 and 446 complete sets of 128 after dropping 4,189 and 8,423 tail marks. Fit two means by minimizing within-side squared deviations of the sorted first 64 phase values. Require 12 on each side, no tie across the cut, earliest loss tie at ten decimals, centers ≥.40 ms apart. Retain 203 sets on 68 files and 17 dates and 442 on 120 files and 33 dates. Label by nearest center, ties to low (1e−13 ms guard on the midpoint).

H1 uses empirical component weights and population standard deviations floored at .05 ms. Compare untruncated natural log densities to a single normal with the same floor and a mixture of .10 ms Gaussian kernels at the 64 training values. H2 scores binary Brier loss on the probability of the high band. Fit 63 training transitions with one added per cell. Compare with one added per class for the marginal and with transitions trained in reverse. Start with the last training label and then update context only.

H3 chooses the smaller absolute log ratio of elapsed time since each band’s last observation to its median training return interval. Ties within 1e−12 go to the recent band. Compare to repeating the recent and choosing the older band. H4 predicts the fraction high in each block of 16 from the last 16, versus the training history and the expanding history. Update after each complete block without smoothing.

## Evidence

| Target | 2015–16 vs rivals | 2022–23 vs rivals | Margin |
| --- | --- | --- | --- |
| H1 log density | −1.06794 vs −.95237 single, −.98579 kernels | −1.08839 vs −.94657, −.99889 | +.05 nat over both |
| H2 Brier | .221135 vs .230553 marginal, .221868 reversed | .218836 vs .229846, .219117 | .01 below both |
| H3 accuracy | 63.06% vs 64.84% recent, 35.16% older | 62.74% vs 66.08%, 33.92% | 60% and +5 points over both |
| H4 absolute error | .17889 vs .17945 training, .16654 expanding | .18279 vs .18380, .17200 | 5% below both |

H1–H3 score 12,992 and 28,288 marks each. H4 scores 812 and 1,768 groups. A binary path’s number of rises minus falls equals last state minus first. Only 94/203 and 200/442 training paths have unequal counts and even those differ by one. The rest give identical forward and reversed matrices. Mean absolute probability differences are .00835 and .00802.

Omitting one date, H1 gains against the single normal range −.130 to −.102 and −.147 to −.122 nat. H2 gains over reverse remain tiny at .000504–.000830 and .000222–.000416. H3 trails repeating by 1.49–2.47 and 2.96–3.57 points. H4 reductions against expanding history stay negative at −9.73 to −5.51% and −7.78 to −5.01%.

In CETI23-305 set 1 the two-band density scores −4.049 vs −1.731 single. In CETI23_20230803_184548_122 set 3 both directions score .3182 vs .2486 marginal. In CETI23-153 set 4 timing gets 28/64 versus 55/64 for repeating. In CETI23-233 set 2 the latest block gives .4531 error versus .2188 for training. Set numbers are one-based before selecting by separation.

## Check and limits

The main script reads spreadsheet XML. A separate openpyxl script rebuilds the groups and scores, weighting each file explicitly by both contributing file and date counts. Scalar log-sum-exp densities, direct reverse-sequence counts and a backward search for the last occurrence of each band reproduced all reported period means to eight decimals.

Selection on P, common signal processing, missed marks and changing source mixtures can affect these contrasts. A gap between retained rows need not mean silence. No raw waveform, independent recordings, caller assignment, hearing, response, identity or meaning was tested. A two-band description of training measurements can fit fluctuations or changes in sampling. Failure here cannot establish the number of sources.

**Next test.** Require an independent source assignment and new files before revisiting a stream model.

## 22 December 2026 · Post-score marginal comparison

The [review](https://github.com/DenisSergeevitch/whales2human/pull/822#pullrequestreview-6453497984) considered the plan. We had already run it locally when we processed the request. The original two-rival gate stays above. The added comparison tests predictive persistence against the training marginal alone.

**The .40 ms separation is a filter.** It accepts 645 of 652 sets. By choosing a split it can produce separated means even for a single diffuse distribution. Only H1 tests whether this model improves prediction of the measured density on later marks. It failed against both rivals in both periods. H2–H4 describe thresholded labels conditional on a selected fit.

| Period | Complete / retained sets | Files / dates | Scored marks | Forward Brier | Marginal Brier | Reduction | Omit-date range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015–16 | 206 / 203 | 68 / 17 | 12,992 | .221135 | .230553 | .009418 | .007219–.011074 |
| 2022–23 | 446 / 442 | 120 / 33 | 28,288 | .218836 | .229846 | .011010 | .009700–.011630 |

Use the mean squared difference between the predicted probability of the **high** label and its 0/1 outcome, one class, as in both original scripts. Adding the complementary class doubles both losses and the equivalent .01 threshold to .02. The corresponding gains are .018837 and .022020. The 64 targets within each set share a fit and history. Average sets within file, files within date and dates equally. Each omission keeps a positive lead. The .01 margin is met only in 2022–23. Persistence shows a small advantage in both periods, short of the stated two-period criterion.

The reversed chain remains a diagnostic of direction. Rebuilding training transition counts confirms identical matrices on 109/203 and 242/442 paths. Across both conditioning states the largest probability changes are .05556 and .05357. A small lead over reversal says little about persistence. The count-based rerun agrees with the earlier two implementations and checks both Brier conventions for every held mark.
