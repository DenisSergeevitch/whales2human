# The first spectral mark on the same date after timing adjustment

T-769 follow-up · @SeiOkami with Codex · 2026-12-26 · Local exploratory result

On 649 annotated codas across 21 previously studied Galápagos dates, adding the full mean residual from ten codas on the same date increased mean Brier loss from **0.24436 to 0.25271**. The 95% date-resampling interval for the gain was **[−0.02140, +0.00722]**. It includes the predeclared +0.005 meaningful gain. The frozen decision is **inconclusive**. A [post hoc check](#post-hoc-shrinkage-of-the-date-correction) with partial corrections gave a small positive gain with an interval spanning zero.

## What was compared

The [frozen plan](plan.md) follows [#769](https://github.com/DenisSergeevitch/whales2human/pull/769), which found that ten codas from the same date could improve the estimated first-mark frequency in this release without conditioning on packet composition. We grouped packets by total click count, tempo over the first two gaps and their order. For each of 420 ordered date pairs, both dates were withheld from the timing model. Among supported codas on the target date, the same ten donors were withheld from all three forecasts' targets. The other ten donors came from the foreign date. The target labels were used only to score their own forecasts. Models used the same 8,838 scored target appearances, which include recurring codas across different date pairings. The scoring units were codas and the outer weights were equal by date. The first mark was masked in a completed annotation, so the comparison carries no inference about behavior after a click.

| Comparison | Target codas | Dates | Mean Brier loss |
| --- | ---: | ---: | ---: |
| Timing class alone | 649 | 21 | 0.244361 |
| Add full correction from ten codas the same date | 649 | 21 | 0.252712 |
| Add full correction from ten codas a different date | 649 | 21 | 0.276574 |
| Broader panel with pooled rate from other dates | 685 | 23 | 0.237768 |
| Broader panel with timing class from other dates | 685 | 23 | 0.239986 |

The same-date correction improved on timing alone on 5 of 21 dates and on the foreign-date correction on 15 of 21. Against timing alone, the mean gain was −0.00835 and the fixed-score leave-one-date gains ranged from −0.01356 to −0.00602. Omitting the date with the most distinct targets (51) gave −0.00772. The weakest date, April 9, had same-date loss 0.30276 against 0.24771 for timing alone. On March 22, the correction gave 0.08110 against 0.17700. Among the 8,838 target appearances, the correction yielded higher loss than timing alone for 3,990 and tied for none.

One of 999 within-timing-class permutations equalled or exceeded the observed gain (one-sided tail 0.002 including the observed allocation). This tail compares the correction with the same procedure after removing the assignment of marks to dates within each class. The uncorrected timing model had lower observed loss. The gain interval and date-omission conditions for a meaningful improvement failed, while the interval's upper endpoint exceeded +0.005. The permutation comparison therefore leaves the registered verdict inconclusive.

On the broader panel, the timing class gave a gain of −0.00222 over a pooled rate, with date-resampling interval [−0.00796, +0.00372] and date-omission range [−0.00341, −0.00123]. Timing helped on 11 of 23 dates. Fifteen codas used the pooled fallback because their timing class lacked support outside the date.

## Post hoc shrinkage of the date correction

A mean residual from ten donors is noisy. We replayed the same 420 ordered pairs, donors and 8,838 scored appearances, multiplying the mean donor residual by a fraction before adding it to the timing estimate and clipping the probability to [0, 1]. [Review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3963#issuecomment-8122405080)

For each evaluation date, we fit the fraction separately for same-date and foreign-date donors. We minimized equal-date mean Brier loss on comparisons between the other 20 dates, using candidates from 0 to 1 in increments of 0.05 and taking the smaller fraction in a tie. We excluded the evaluation date from both donor roles and from the training data used to compute timing rates for those comparisons. This additional exclusion can reduce class support, so tuning uses the pooled Laplace estimate when fewer than ten training codas remain in a class. We apply the chosen fractions to the original timing probabilities and donor residuals for the evaluation date. Within a date, pairs have equal weight and each target has equal weight within its pair.

The same-date fractions ranged from 0.30 to 0.45. Timing-only Brier was 0.244361, and the partial same-date correction brought it to 0.239246, a gain of **+0.005115**. Ten of 21 dates improved. The 95% fixed-score date-resampling interval was **[−0.001757, +0.012958]** and includes both zero and the predeclared useful gain of +0.005. Foreign-date fractions were 0 or 0.05 and the foreign-date gain was −0.000116. The review reported a similar positive same-date gain. The fractions and scores here use the explicit exclusion from timing-rate training as well as donor and scoring roles.

In 499 permutations of first marks within timing classes, none reached the observed same-date gain. Each permutation recomputed timing rates, donor residuals and the fractions. The conditional tail including the observed allocation was 0.002. The correction and this check were chosen after seeing the original score. The interval, overlap between pairs and reuse of dates limit the evidence for a practically useful gain on fresh data. Caller composition, recording conditions and annotation remain unresolved.

## Coverage and scope

Gašper Beguš deposited the 2026 [S03 Galápagos spectral table](../../SOURCES.md#s03-galapagos-codas) used here. The replay verifies SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` for `codasp.galapagos.20260423.csv`. Of 687 rows from 23 already studied dates between February 15 and May 4, 2023, two had fewer than three clicks, none were flagged as duplicate timing vectors and all remaining first marks were available. Two dates provided fewer than 20 eligible codas. Among 9,020 candidate target appearances on the remaining 21 dates, 182 lacked timing-class support. Every ordered pair cleared the five-target floor. Date pairs can share records and dates can share animals. The intervals describe resampling of fixed date scores.

The first automatic mark is an annotation. Different callers, recording channels and annotation conditions can all affect it. A within-caller test would require the same independently assigned callers across comparable recordings, with independently checked marks and documented coverage. The S03 ledger records no apparent separate dataset licence. Original rows, private case lists and private joins are excluded from this branch. Local scoring was authorized after the plan was committed and before any public draft.

## Replay

Use the original S03 CSV with Python 3.11 or later. Both implementations parse the original source and reproduce the counts, comparisons, date intervals and permutations. The independent checker enumerates comparisons separately. With the optional private case file it also verifies every donor, target and forecast to absolute tolerance 10⁻¹².

```sh
python -I -X utf8 experiments/recheck-s03-first-mark-date-residual/score.py /path/to/S03.csv --cases /private/path/cases.json
python -I -X utf8 experiments/recheck-s03-first-mark-date-residual/check.py /path/to/S03.csv --cases /private/path/cases.json
```

To reproduce the private miss lists from the case file, select primary target rows where the same-date forecast has squared error at least as large as the timing-only or foreign-date forecast, respectively. For the broader comparison, select rows where timing-class error is at least as large as pooled error. Pair scoring yields 3,990 such appearances against timing alone and 4,024 against the foreign-date correction. Broader timing-class scoring yields 308 such codas, including the 15 pooled fallbacks.

The post hoc script requires NumPy and uses the same pinned CSV.

```sh
python -B -X utf8 experiments/recheck-s03-first-mark-date-residual/review_shrinkage.py /path/to/S03.csv
```
