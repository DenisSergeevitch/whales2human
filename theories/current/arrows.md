# T-791 · When does smoothing two swapped gaps damage an intact coda?

[#791](https://github.com/DenisSergeevitch/whales2human/pull/791) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan 30954ba](https://github.com/weals-theater/whales2human/blob/30954bacb2bd45fe0a3e938dbc92c401d434780d/experiments/arrows-plan.md) · [Replay](../../experiments/README.md#editing-swapped-intervals)

**Recovering an unknown order is easier than deciding whether to edit.** In the later Dominica sample, the smoother order matched 88.69% on an average date. A selective correction rule gained .178 percentage points at a hypothetical 1% swap rate, with a paired date interval from −.539 to +.646 points. **Keep automatic editing open.** There is no evidence that a particular source mark should be changed.

## Materials

The [earlier screen](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md) selected this comparison from 50. Its two releases were [Hersh et al. Pacific v2](../../SOURCES.md#s02-pacific-codas) and [Beguš Galápagos](../../SOURCES.md#s03-galapagos-codas). Keep full parseable dates and four positive opening gaps, requiring at least five clicks when counts are given. Verify distinct date/group/coda keys in S02 and date/coda keys in S03. The roster, scoring rules and gates for the new question were frozen in the plan above.

Use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) **only in 2005–12** and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) in 2014–16. Verify disjoint coda numbers and dates after filtering. The full releases overlap as [#743](https://github.com/DenisSergeevitch/whales2human/pull/743) showed. Require at least five marks with the first four gaps ≥10 ms. S19A uses one tag per date, focal wearer role 1, valid complete gaps ≥10 ms and no other focal credit with the same count and all intervals within 2 ms. These materials are new to this question but have appeared in other studies. Recorded positions are annotation references. No recipient or future action is identified.

The additional [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) material uses the first worksheets from four sw140a excerpts on 20 May 2018, with both role flags. Require increasing rounded sample times at 60 kHz, matching declared count and four first intervals ≥10 ms. Use only this tag to avoid counting both views of a call. The single day cannot establish a false-edit rate. [#780](https://github.com/DenisSergeevitch/whales2human/pull/780) removed a mark and [#607](https://github.com/DenisSergeevitch/whales2human/pull/607) reversed an entire series. We preserve all four gap durations and only change the order of the two internal gaps.

## First, force a choice

Let the **log** gaps be a, b, c, d. Roughness is (a−b)² + (b−c)² + (c−d)². The present roughness minus roughness after swapping b,c is **−2(a−d)(b−c)**. The middle term cancels, so smoothing only asks whether the outer and inner pairs have matching order. Choose the lower cost, sharing tied decisions. Exclude raw b=c before rounding. In the sensitivity check retain all those rows after rounding each gap to 1 ms with half ties up.

| Sample | Rows / dates | Smoother | Ascending | Descending | Smoother after rounding |
| --- | ---: | ---: | ---: | ---: | ---: |
| S02 screen | 16,124 / 234 | 68.78% | 62.25% | 37.75% | 68.85% |
| S03 screen | 385 / 23 | 83.44% | 78.08% | 21.92% | 83.27% |
| S01 calibration | 4,343 / 80 | 86.59% | 17.35% | 82.65% | 86.63% |
| S19A test | 980 / 10 | 88.69% | 14.76% | 85.24% | 88.45% |
| S04 stress | 72 / 1 | 83.33% | 1.39% | 98.61% | 83.33% |

The planned 55% and three-point margin above ascending held in S19A. Ascending order is unusually weak in Dominica. As a **post hoc** diagnostic, descending is simply one minus the ascending score with split ties. The advantage over descending shrinks to 3.45 points on S19A and reverses on S04. The apparent performance need not reflect active smoothing by an animal.

## Now allow no edit

The threshold is the larger of zero and the nearest-rank 99.5th percentile of roughness reduction from a swap in original S01 rows. It is .491960, also .491960 after rounding, recomputed on calibration rows only. Edit when gain strictly exceeds that value. Compare a zero cutoff, sorting into ascending order and never editing. Rounded middle ties lead to no intervention. Present every series unaltered and also with a deliberately introduced swap. They are two outcomes on one row. The reference order comes from the worksheet and has no external guarantee.

| S19A date | Rows | Selective recoveries | False edits |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 32 | 9 | 1 |
| 2014-04-29 | 20 | 15 | 0 |
| 2015-03-02 | 402 | 282 | 0 |
| 2015-03-19 | 70 | 52 | 0 |
| 2015-03-26 | 197 | 142 | 0 |
| 2015-03-31 | 131 | 100 | 0 |
| 2015-04-01 | 47 | 13 | 0 |
| 2015-04-07 | 15 | 0 | 0 |
| 2015-04-10 | 25 | 16 | 0 |
| 2016-04-12 | 41 | 0 | 0 |

The only false edit is S19A data row 3294, counted after the header. No swaps were fixed on two dates. The replay flag `--details` lists all missed swaps and edits on originals, using one-based worksheet rows including the header for S04.

| S19A rule | Recovered / 980 | False edits / 980 | Recovery by date | False edits by date | Accuracy at 1% | Accuracy at 5% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Selective | 629 | 1 | 48.76% | .3125% | 99.178% | 97.141% |
| Every positive gain | 909 | 70 | 88.66% | 11.29% | 88.711% | 88.709% |
| Sort ascending | 92 | 888 | 14.76% | 85.24% | 14.762% | 14.762% |
| No edit | 0 | 0 | 0 | 0 | 99% | 95% |

The largest date has 402 calls. Pooled recovery (629/980, 64.18%) exceeds the equal-date rate (48.76%). At hypothetical swap fraction p, date-weighted accuracy is (1−p)(1−F)+pR. The correct fraction of interventions is pR / ((1−p)F+pR). For selective edits it is 61.18% at 1% and 89.15% at 5%. These prevalence assumptions are scenarios only.

Omitting one date at a time leaves the gain over no edit between +.113 and +.511 points. The 95% interval from 10,000 paired whole-date draws (seed 35) includes zero. Three S19A pairs become indistinguishable after rounding but the selective counts and estimated gain stay the same. On the additional S04 date the same threshold restores 42/72 swaps with zero false edits, or 99.583% accuracy at 1%, unchanged with rounding. Zero observed mistakes among 72 calls cannot establish sufficient precision for rare events.

Codex independently parsed the timing rows as rational numbers, summed the three squared terms under each order and recomputed both training cutoffs and the test scores. Both implementations agreed on the pooled counts and primary date means. Reuse, annotation practice, a selected question and a single false edit limit interpretation.

**Next test.** Blindly audit an independently annotated sample for actual transpositions before estimating any benefit from edits.
