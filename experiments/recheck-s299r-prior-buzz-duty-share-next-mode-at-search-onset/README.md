# Recent buzz time and the next click mode

Recent buzz time failed to improve the same tagged whale's next-mode forecast at an annotated regular search onset. On 464 opportunities from 12 previously studied date groups, adding the share of marked time in completed buzzes worsened equal-date log loss from 0.546196 to 0.554934 nats per forecast. The test detected just 20/500 planted contrasts of 10 percentage points. A useful biological effect remains unresolved.

## Archive and comparison

The [frozen plan](plan.md) was committed as `66eab2c6f6b8094499c4e826130eea4dc17e74a3` before opening the original source input. Scoring was authorized locally before a public draft. Use the [S299R source ledger](../../SOURCES.md#s299r-regular-search-trains) for the precise release, credit and rights. Isojunno et al. (2021) prepared the acoustic, movement and position summaries from recordings collected by the 3S teams. The release hash was verified. No separate redistribution license was identified. The analysis uses the same 15 tag views and 12 date groups as [#2472](https://github.com/DenisSergeevitch/whales2human/pull/2472) and [#3056](https://github.com/DenisSergeevitch/whales2human/pull/3056). Overlapping views and midnight continuations share a fold. There are no new encounters.

The forecast is conditional on the archived regular-search onset. The target is the next marked BUZZ or RC of the same whale before experiment exposure, within its mark-defined segment and at least one second after the anchor start. The cue is time spent in completed BUZZ marks as a share of marked BUZZ and RC time in the past minute. The place-adjusted baseline includes earlier mark count and recency, personal tempo, depth, pitch, prior depth change, elapsed time and interpolated archive position. The prefix comparison omits position on the same rows. The broader comparison tests the previous mode and pause age on opportunities with one admissible predecessor.

## Forecast scores

Gains are baseline loss minus augmented loss. Intervals use the planned percentile resampling of date groups. Brier scores are pooled.

| Comparison | Opportunities | BUZZ | Equal-date log loss before → after | Gain (95% interval) | Brier before → after |
| --- | ---: | ---: | ---: | --- | ---: |
| Prior buzz share with archive position | 464 | 119 | 0.546196 → 0.554934 | −0.008739 [−0.026859, +0.006600] | 0.193248 → 0.196399 |
| Prior buzz share on the same rows without position | 464 | 119 | 0.515276 → 0.525313 | −0.010037 [−0.032201, +0.008026] | 0.189938 → 0.193511 |
| One predecessor's mode and pause age | 2,232 | 483 | 0.532202 → 0.532479 | −0.000277 [−0.003903, +0.003414] | 0.168947 → 0.169626 |

The primary gain was positive on 5/12 groups. Removing the largest group, with 113 marks and 38 BUZZ successors, gave −0.007502 nats. All 12 leave-one-scored-date primary gains were negative (−0.012750 to −0.002087). The broader comparator gained on 6/12 groups and reached +0.000462 after omitting its largest group. At the frozen probability cutoff of 0.5, the primary baseline missed 125 cases and the augmented model 129, including ten cases missed only with the cue. In the broader test the counts were 485 and 491, including 13 cases missed only by the augmented model. The full case and error list is kept privately. Among primary augmented predictions in [0.6, 0.8), the actual buzz fraction was 6/20, compared with a mean predicted probability of 0.683. The replay prints the other bins.

### Post hoc plain-rate comparison

The [review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3952#issuecomment-8123305783) prompted a constant forecast using the pooled BUZZ rate on the other dates in each held-date fold. Equal-date log losses are

| Comparison | Plain rate | Baseline | With cue |
| --- | ---: | ---: | ---: |
| With position | 0.536105 | 0.546196 | 0.554934 |
| Without position | 0.536105 | 0.515276 | 0.525313 |
| One predecessor | 0.540829 | 0.532202 | 0.532479 |

The position-adjusted baseline loses to the plain rate on this score. Their pooled Brier losses are 0.193248 and 0.193827 respectively. Date group 1 (sw16_126, 10 starts and 1 BUZZ) contributes 78% of the primary loss increase. Omitting its scored gain gives −0.002087 nats across the remaining dates, without refitting. This check was selected after scoring. To replay it on the private ledger generated below, run `python -I -X utf8 experiments/recheck-s299r-prior-buzz-duty-share-next-mode-at-search-onset/constant_check.py path/to/cases.json`.

| Date group in score order | Primary opportunities / BUZZ | Primary gain | Broader opportunities / BUZZ | Broader gain |
| --- | ---: | ---: | ---: | ---: |
| 1 | 10 / 1 | −0.081901 | 147 / 8 | −0.010234 |
| 2 | 38 / 7 | −0.026151 | 111 / 27 | +0.002826 |
| 3 | 8 / 1 | +0.015734 | 272 / 19 | −0.005263 |
| 4 | 26 / 10 | +0.011940 | 109 / 34 | −0.001810 |
| 5 | 57 / 5 | +0.004822 | 186 / 37 | +0.000620 |
| 6 | 32 / 8 | −0.009943 | 118 / 25 | +0.009119 |
| 7 | 12 / 1 | −0.023204 | 78 / 20 | +0.007236 |
| 8 | 38 / 7 | −0.023336 | 179 / 51 | +0.005318 |
| 9 | 23 / 6 | +0.035384 | 141 / 24 | −0.006830 |
| 10 | 113 / 38 | −0.022345 | 552 / 122 | −0.008402 |
| 11 | 58 / 22 | −0.002661 | 133 / 53 | +0.008049 |
| 12 | 49 / 13 | +0.016797 | 206 / 63 | −0.003955 |

The archive gave 9,391 rows, 171 provably empty marks and 26 excess exact mark copies. Of 7,269 distinct RC candidates, 3,802 failed the mark or time screen, 1,045 lacked a usable same-segment predecessor or successor, 25 failed the lead margin, and 165 lacked context, leaving 2,232. Of those opportunities, 239 were too early in an observed segment, 1,509 had only one prior mode in the minute, and 20 lacked position, leaving 464. Among 2,422 RC candidates with reconstructed predecessors and successors before the timing and context screens, 22 successor labels differed from the archived next-label field. Seventeen were in the broader score and nine in the primary score. The target uses the reconstructed successor as planned.

## Sensitivity and scope

The planted comparisons use the actual opportunity structures, with date and segment correlation and the full held-date decision. Each cell lists positive decisions / unresolved simulations out of 500 attempted draws.

| Comparison | No effect | +5 percentage points | +10 percentage points |
| --- | ---: | ---: | ---: |
| Prior buzz share with archive position | 6 / 49 | 6 / 53 | 20 / 61 |
| Prior buzz share without position | 5 / 29 | 17 / 32 | 29 / 41 |
| One predecessor | 3 / 0 | 2 / 0 | 24 / 0 |

The primary fitted interquartile probability contrast was +3.55 points [2.91, 4.18]. It coexisted with worse forecasts, incomplete within-date cue overlap and 4.0% recovery at the planned +10-point effect. That contrast does not support an exclusion at the planned effect size. The wider comparison recovered 4.8% despite having 2,232 cases. The observed loss comparison shows the outcome of these rules on the marked archive. To estimate a real-time transition effect with adequate adjustment, use independently dated deployments with timestamped click prefixes, continuous motion, documented availability of location fixes, and verified recording coverage. The retrospective RC label and its interpolated place are not real-time inputs. Neither an unmarked silence nor another whale's action is inferred.

## Replay

Use Python 3.11+, NumPy 1.26.4 and SciPy 1.16.2 (versions used for the local replay). Both programs limit linear algebra to one thread and verify the pinned source SHA-256. Supply original Supplement_data.csv from outside Git and a private path to the case ledger.

```sh
python -I -X utf8 experiments/recheck-s299r-prior-buzz-duty-share-next-mode-at-search-onset/score.py /path/to/Supplement_data.csv --cases /private/cases.json
python -I -X utf8 experiments/recheck-s299r-prior-buzz-duty-share-next-mode-at-search-onset/check.py /path/to/Supplement_data.csv --cases /private/cases.json
```

The checker independently reconstructs the opportunities using rational seconds and refits the empirical folds with a second optimizer. Expect `INDEPENDENT_CHECK PASS` on 7,269 RC candidates and 3,160 held-date predictions, with maximum absolute probability agreement within 2e-5. The observed difference was 1.16e-7. Scores, calibration and all stopped cases can be regenerated locally.
