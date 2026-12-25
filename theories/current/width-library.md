# T-743 · How wide should the fourth-gap forecast be on another archive?

[#743](https://github.com/DenisSergeevitch/whales2human/pull/743) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan c1d5f0c](https://github.com/weals-theater/whales2human/blob/c1d5f0c92c1d0ea3b218702f2bc458a29f7b077f/experiments/width-library-plan.md) · [Replay](../../experiments/README.md#fourth-gap-forecast-width)

**[Correction](#correction-for-shared-observations).** We inadvertently included 933 of 980 test cases in the library. With the planned date split, coverage by date fell to 73.53% locally, 50.02% in the Pacific and 26.28% in Galápagos. Retire the joint external advantage. The local result remains open. Use the [corrected replay](../../experiments/README.md#fourth-gap-date-correction).

## Withdrawn analysis, kept for audit

**Original interpretation, superseded.** After four clicks, an interval forecast using variation among historical openings with similar rhythms scored better than a fixed width. It also beat a width from historical calls matched only on elapsed time on all ten evaluation dates. This asks when a **marked fifth click** occurs, conditional on its existence. It does not estimate whether the coda will continue, whether another whale heard it, or a response.

## What we knew and when

The original question was one of 50 exploratory screens frozen together locally (batch revision `66e8811978187b795dcfae9fd6b4e7a377f16624`). The public [plan](../../experiments/width-library-plan.md) recorded the known scores for 24 neighbors, the fixed width and its shuffled comparison before we tried 12, 48 or tempo alone. We report all of these tests. We retain the original 24 even though 12 scored better on this sample.

[#664](https://github.com/DenisSergeevitch/whales2human/pull/664) studied uncertainty in a different role's timing. [#719](https://github.com/DenisSergeevitch/whales2human/pull/719) scaled endings across calls and [#724](https://github.com/DenisSergeevitch/whales2human/pull/724) compared historical labels. Here every forecast has the same center. Only width changes.

## Who and what counts

From [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues), 7,766 of 8,719 DominicaCodas rows on 98 date strings in 2005–16 had five marks and four initial intervals ≥10 ms. This forms the library. On [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment), select one receiver per date in 2014–16. Of 1,078 wearer rows, 45 failed the role, length or interval filters and 53 had conflicting wearer credits that day on another tag with the same count and every interval within 2 ms. We scored 980 rows on ten dates. The requirement for 5–41 clicks and valid gaps throughout uses later marks for eligibility. No later time, final length, identity or label goes into the forecast.

The original report incorrectly claimed disjoint dates. The releases overlap. Same population, overlapping field teams, recurring animals, annotation conventions and within-day dependence constrain transfer. Requiring a marked continuation excludes missing or ambiguous endings. A role credit cannot verify a direct acoustic path.

## Estimating uncertainty

Find 24 historical rows closest in Euclidean distance on the first three log intervals in seconds. Center every forecast on the median of their log fourth gaps. The original **full width** is the difference between their 90th and 10th percentiles. Center this width symmetrically. Score in natural log units by width plus ten times distance outside the interval. Lower is better. Estimate the fixed half-width from the 80th percentile of absolute errors on historical dates left out in turn. Its full width is 0.259667. The shuffled score averages the local widths over all assignments within date.

| Width rule | Mean score | Coverage by date | Misses / 980 |
| --- | ---: | ---: | ---: |
| Original 24 | .307223 | 80.04% | 213 |
| Fixed | .339705 | 89.97% | 127 |
| Shuffled within date | .338613 | — | — |
| 12 neighbors | .291872 | 74.99% | 267 |
| 48 neighbors | .311245 | 81.96% | 196 |
| 24 by log opening span | .442720 | 91.18% | 94 |

Tempo alone selects 24 neighbors by log total duration through click 4. Their fourth-gap spread can mix different rhythms with the same duration. This comparator holds the original center fixed and tests just that way to set width. The score penalizes unnecessarily wide intervals even when they miss less often.

| Tag | Rows | Original 24 | Fixed | Tempo | Original coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| 061b | 402 | .41230 | .43826 | .59153 | 73.13% |
| 078a | 70 | .32244 | .34801 | .40687 | 82.86% |
| 085a | 197 | .24255 | .30042 | .37272 | 82.74% |
| 090a | 131 | .23707 | .27948 | .39007 | 84.73% |
| 091a | 47 | .47008 | .46100 | .52865 | 74.47% |
| 097a | 15 | .26749 | .25967 | .30566 | 100% |
| 100a | 25 | .17379 | .26344 | .28531 | 92% |
| 103a | 41 | .17908 | .26631 | .68653 | 80.49% |
| 106a | 32 | .42253 | .45965 | .50907 | 75% |
| 119a | 20 | .34490 | .32080 | .35079 | 55% |

Each date gets equal weight. Pooled coverage is **767/980 (78.27%)**. On 119a the original covered only **11/20**, losing to the fixed width. S19A data row 3514 (header excluded) placed the fifth click 147.74 ms after the fourth against limits 154.55–195.87 ms. The replay option `--misses` prints every such error. Average coverage near 80% does not ensure calibration on a particular day.

| Difference in score | Mean | Date wins | Omit one date | 95% bootstrap |
| --- | ---: | ---: | ---: | ---: |
| Fixed minus 24 | .03248 | 7/10 | .02613 to .03877 | .00972 to .05543 |
| Shuffled minus 24 | .03139 | 10/10 | .02649 to .03483 | .01532 to .04732 |
| Tempo minus 24 | .13550 | 10/10 | .09417 to .14990 | .06916 to .22955 |
| Fixed minus 12 | .04783 | 9/10 | .04037 to .05382 | .02652 to .07102 |
| Fixed minus 48 | .02846 | 9/10 | .02200 to .03517 | .00877 to .04790 |

These are 10,000 paired date draws conditional on the fitted predictions. They do not correct for the search across 50 questions or variation in the historical library. Codex independently regrouped the original rows with rational interval comparisons, computed pairwise distances, interpolated order statistics and averaged over cyclic width shifts. All six scores and five coverages agreed within 10⁻¹⁵. This validates the arithmetic on reused recordings.

**Next test.** Freeze 24 neighbors and test a separately annotated collection with untouched dates and independently verified fifth marks.

## What happened outside Dominica?

[Transfer plan 078635e](https://github.com/weals-theater/whales2human/blob/078635e0a6ac32ada13e4662e0cad6b5b6f77b66/experiments/width-library-transfer-plan.md) · [Replay](../../experiments/README.md#fourth-gap-transfer)

**Superseded by the calendar split below.** The original widths covered only **49.99%** on an average Pacific date and **25.61%** on an average Galápagos date. All three primary score differences pointed in the proposed direction in both archives. The joint claim stays open under its plan because coverage failed the 70–90% check in both, and the Pacific advantage over tempo depends on the dates included. The Dominica result above remains local.

The historical library, neighborhood sizes, common center, fixed width and loss above were frozen. No external observation contributed to fitting. In [Hersh et al. S02, Pacific table v2](../../SOURCES.md#s02-pacific-codas), 37 of 24,237 records lacked an eligible full date before 2023 consistent with the year. Another 7,588 failed the five-click or minimum-gap checks. In [Beguš S03, Galápagos 2023](../../SOURCES.md#s03-galapagos-codas), 302 of 687 lacked four qualifying gaps. All date/group/coda keys in S02 and date/coda keys in S03 were unique among date-eligible rows. Require the first four gaps ≥10 ms, including the target, conditional on a fifth mark. Only gaps 1–3 enter the prediction.

The releases were separate from the Dominica screen and have been reused for other questions such as [#623](https://github.com/DenisSergeevitch/whales2human/pull/623). S02 itself includes older Galápagos material. These are separate releases with disjoint observation years, without assuming independent populations, complete individual histories or identical annotation.

| Archive | Dates | Cases | 24 | Fixed | Shuffled | Tempo | 12 | 48 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S02 | 233 | 16,612 | 2.17996 | 2.42413 | 2.23739 | 2.18152 | 2.21290 | 2.17513 |
| S03 | 23 | 385 | 4.20356 | 5.02882 | 4.28419 | 4.49076 | 4.22271 | 4.24352 |

Lower scores are better, with each date weighted equally. Pooled coverage gives every eligible row the same weight. The latter was **9,885/16,612 (59.51%)** for S02 and **103/385 (26.75%)** for S03. S02 data row 2 had a fourth interval of 119 ms against limits 121.06–137.67 ms. S03 row 10 had 319.44 ms against 162.58–241.13 ms. Row numbers exclude headers. The replay option `--details` prints each date and every missed interval.

| Rival minus 24 | Mean | Date wins | Omit one date | 95% date bootstrap |
| --- | ---: | ---: | ---: | ---: |
| S02 fixed | .24417 | 154/233 | .23738 to .24664 | .19588 to .29287 |
| S02 shuffled | .05744 | 180/233 | .05527 to .05874 | .04360 to .07238 |
| S02 tempo | .00156 | 139/233 | −.00357 to .00701 | −.04210 to .04331 |
| S03 fixed | .82526 | 23/23 | .78654 to .86033 | .68753 to .97054 |
| S03 shuffled | .08063 | 14/23 | .07276 to .09175 | .03173 to .12938 |
| S03 tempo | .28720 | 17/23 | .23708 to .32534 | .11233 to .46791 |

Each bootstrap uses 10,000 paired resamples of whole dates, seed 743. Shared expeditions, recurring individuals or different calendar-day definitions can make dates dependent. A better average interval score can coexist with large numbers of misses when even the alternatives fit poorly.

### Does restricting to familiar rhythms help?

The 95th percentile of nearest distances across historical dates was .087704 in Euclidean log-gap units, excluding the query date from its reference set. **4,699/16,612** S02 and **285/385** S03 openings exceeded this distance to the frozen library. Repeating the same comparison inside that threshold, shuffling only among retained calls per day, gave the following.

| Archive | Cases / dates | 24 | Fixed | Shuffled | Tempo | 24 coverage by date | 24 pooled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S02 | 11,913 / 228 | 1.83340 | 1.94468 | 1.86834 | 1.79034 | 54.13% | 66.18% |
| S03 | 100 / 16 | 3.24082 | 3.65374 | 3.32131 | 3.32263 | 45.98% | 41.00% |

The in-range Pacific score now favors tempo by .04306 (paired 95% interval −.00022 to .08889). Restricting the opening still leaves poor coverage. It changes both rows and dates and cannot separate rhythm mix, timing precision, coda boundaries or a changed conditional distribution of the fifth mark. Codex independently replayed row selection with rational arithmetic, stable full sorting of distances, interpolated quantiles and cyclic assignment of widths. All 24 score means and the four primary coverage means agreed within 10⁻¹² before rounding.

**Next test.** Use independently verified fifth marks on new dates to distinguish bias in the common center from underestimation of spread, with a separate calibration split. There is no evidence here about another animal's response.

## Correction for shared observations

**The original 80.04% is invalid as evidence of transfer.** During the
[related deletion audit](https://github.com/DenisSergeevitch/whales2human/pull/780)
we found that the script loaded every eligible DominicaCodas row, despite
the [original plan](../../experiments/width-library-plan.md) specifying
2005–12. I counted different file names and date strings as evidence of
separation without checking calendar years and shared identifiers.
The earlier arithmetic check repeated the same selection error.
The corrected local comparison stays **open**. **Reject the joint
external advantage** because tempo now scores better in the Pacific
table. Use the [corrected replay](../../experiments/README.md#fourth-gap-date-correction)
for all three archives. Keep the preceding figures only to document
the error and reproduce the earlier analysis.

### How much overlap?

The 8,719 [S01](../../SOURCES.md#s01-dominica-dialogues) rows span
2005–16. The two complete Dominica tables share **3,774 identifiers
and 14 calendar dates**. Of the original 7,766 eligible library rows,
3,392 fall outside 2005–12. Their inclusion gave 98 distinct date strings
but only 94 calendar dates. **933 of 980** evaluated
[S19A](../../SOURCES.md#s19a-retagged-deployment) rows matched an eligible
training record on identifier, calendar date and all four gaps, including
the target. The forecast could see the exact example. The two Pacific
tables remain separate from Dominica. Their first comparison nevertheless
used a different reference library from the one described.

Normalize the source day, month and year, including the two month names
in the retagged table. Keep the 4,374 eligible historical rows on 80 dates
from 15 January 2005 to 3 June 2012. The code requires disjoint identifiers
and dates from the entire retagged table. No evaluated four-gap vector
matches the corrected library exactly. Recompute the common center,
all widths, the fixed full width (.272855) and the opening distance
cutoff (.107547). Keep the original test rows and all scoring rules.
The fixed width and distance cutoff still use historical leave-date-out
predictions. Neither was tuned on an evaluation set.

### Corrected scores

Lower scores are better. The columns numbered 12, 24 and 48 differ only
in the number of neighbors setting width. All use the same center from
24 neighbors. Each date gets equal weight.

| Release | Cases / dates | 24 | Fixed | Shuffled | Tempo | 12 | 48 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica S19A | 980 / 10 | .381257 | .389775 | .406793 | .553827 | .402808 | .368929 |
| Pacific S02 | 16,612 / 233 | 2.174533 | 2.424737 | 2.230977 | 2.156538 | 2.222152 | 2.174089 |
| Galápagos S03 | 385 / 23 | 4.235004 | 4.974796 | 4.304729 | 4.388051 | 4.278852 | 4.264993 |

| Release | 24 by date | 24 pooled | Fixed by date | Tempo by date | 12 by date | 48 by date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A | 73.53% | 688/980 (70.20%) | 87.43% | 91.45% | 68.08% | 76.59% |
| S02 | 50.02% | 9,773/16,612 (58.83%) | 45.22% | 57.12% | 44.12% | 53.32% |
| S03 | 26.28% | 107/385 (27.79%) | 14.85% | 21.11% | 24.30% | 23.62% |

The original 24 beat tempo on all ten Dominica dates. But 12 neighbors
now lose to fixed width and fall below the planned 70% coverage floor.
Only five dates favor 24 over fixed. On 119a just 10 of 20 calls were
covered. The replay prints each date and every miss with `--details`.

| Difference | Mean | Wins | Omit one date | 95% paired date bootstrap |
| --- | ---: | ---: | ---: | ---: |
| S19A fixed − 24 | .00852 | 5/10 | .00134 to .02035 | −.02399 to .03749 |
| S19A shuffled − 24 | .02554 | 8/10 | .01830 to .02955 | .00832 to .04471 |
| S19A tempo − 24 | .17257 | 10/10 | .13983 to .18634 | .09787 to .26003 |
| S19A fixed − 12 | −.01303 | 5/10 | −.01997 to .00496 | −.05742 to .02238 |
| S19A fixed − 48 | .02085 | 6/10 | .01494 to .02886 | −.00552 to .04549 |
| S02 fixed − 24 | .25020 | 159/233 | .24277 to .25274 | .20083 to .30138 |
| S02 shuffled − 24 | .05644 | 170/233 | .05451 to .05819 | .04159 to .07174 |
| S02 tempo − 24 | −.01799 | 137/233 | −.02272 to −.01184 | −.06533 to .02709 |
| S03 fixed − 24 | .73979 | 23/23 | .69882 to .76527 | .58582 to .90983 |
| S03 shuffled − 24 | .06973 | 17/23 | .05857 to .07680 | .02631 to .11577 |
| S03 tempo − 24 | .15305 | 15/23 | .10500 to .19238 | −.04770 to .35887 |

The bootstrap uses 10,000 draws, seed 3351 on S19A and 743 on each
external archive. On S02 the mean loss favors tempo despite more dates
favoring 24. This fails the joint direction criterion of the
[transfer plan](../../experiments/width-library-transfer-plan.md).
The uncertainty interval includes zero, so these data do not establish
a definite advantage for tempo either.

### Corrected restriction to familiar openings

| Release | Excluded rows | Retained rows / dates | 24 | Fixed | Shuffled | Tempo | 24 coverage by date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A | 34 | 946 / 10 | .36144 | .36621 | .37812 | .54600 | 74.19% |
| S02 | 3,876 | 12,736 / 231 | 1.82578 | 1.95463 | 1.86395 | 1.77537 | 53.24% |
| S03 | 274 | 111 / 17 | 3.24334 | 3.54425 | 3.31747 | 3.26036 | 45.11% |

Even familiar Pacific openings remain poorly covered. Restricting S19A
to this subset is an additional descriptive check. The corrected
comparison is a repair on known data. Codex independently reconstructed
the historical filter, the 933 exact identifier and gap overlaps, the
wearer selections, all 36 mean losses and six primary coverages using
rational parsing, full distance sorting and cyclic width assignments.
The maximum discrepancy in the means before rounding was below 10⁻¹².

Future work needs separate calibration and evaluation days with verified
fifth marks. This analysis does not measure a recipient's behavior.
