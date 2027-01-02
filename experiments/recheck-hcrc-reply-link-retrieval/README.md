# Recovering the question behind a Map Task reply

@SeiOkami with Codex · 2026-12-26 · [Frozen plan](plan.md) · Exploratory human positive control after [#2385](https://github.com/DenisSergeevitch/whales2human/pull/2385)

**History did not improve selection of the source question.** The nearest completed question and both fitted models recovered the same 792 of 801 links with competing candidates. The component-weighted accuracy was 98.78% for all three. Even perfect recovery on this eligible set would add only 1.22 points, below the registered 5-point threshold. This bounds improvement on the observed eligible set.

## Recovering links

Both fitted models missed the same nine links, two at follower starts and seven at giver starts. Results were identical in all four map/participant folds and in every whole-fold omission. Adding prior speech improved mean conditional log loss from 0.11486 to 0.09317 nats (gain 0.02169, four-component 95% interval 0.01554 to 0.02784). It increased probability assigned to the annotated links on average without changing any top choice. The intact-lag placebo could change at least one candidate history on 431 of 801 starts. Its median and 95th-percentile top-choice gains were both zero across 999 shuffles. The observed gain was also zero.

| Follower clock shift | Competing starts | All three methods correct | History minus proximity accuracy |
| --- | ---: | ---: | ---: |
| −0.10 s | 832 | 822 | 0.00 points |
| 0 s | 801 | 792 | 0.00 points |
| +0.10 s | 743 | 733 | 0.00 points |

At the nominal clock, the raw counts by fold were 238, 197, 132 and 234. The archive yielded 2,605 uniquely defined reference links. The timing window excluded 621 and prefix coverage excluded 337. Among 1,647 links whose question remained available, 846 stood alone in their candidate pool and 801 had competitors.

## Wider calibration

Of 27,084 starts, 6 tied and 4,431 lacked the covered prefix. The remaining 22,647 starts included 11,116 without a candidate and 11,531 with at least one candidate. Of these, 7,215 had exactly one candidate, and 1,679 had only unknown labels. The calibration used 9,852 B starts, 1,647 positive pairs and 12,694 explicitly different-game pairs. Another 3,127 pairs had unknown relations.

| Follower clock shift | B starts | Proximity Brier | With history | Gain [95% interval] |
| --- | ---: | ---: | ---: | --- |
| −0.10 s | 9,845 | .057280 | .050305 | .006975 [.005993, .007957] |
| 0 s | 9,852 | .056502 | .049554 | .006947 [.006093, .007802] |
| +0.10 s | 9,831 | .055684 | .048695 | .006989 [.006033, .007945] |

Nominal Brier gains by fold were .006286, .006747, .007467 and .007290. Omitting one component gave .006774–.007168. Weighted label prevalence was 12.69%. The lower Brier score does not imply well-calibrated probabilities throughout. In the 0.5–0.6 bin the history model averaged 0.543 with a weighted observed rate of 0.878. The nominal reliability curves below show weighted predicted and observed rates with unweighted pair counts. Replay emits the same table for each shift.

| Probability bin | Proximity n | Mean forecast | Observed | History n | Mean forecast | Observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.0–0.1 | 9,610 | .048 | .002 | 9,947 | .030 | .002 |
| 0.1–0.2 | 2,050 | .138 | .024 | 1,474 | .141 | .012 |
| 0.2–0.3 | 768 | .246 | .236 | 664 | .247 | .066 |
| 0.3–0.4 | 697 | .352 | .585 | 535 | .353 | .361 |
| 0.4–0.5 | 816 | .449 | .834 | 907 | .455 | .744 |
| 0.5–0.6 | 362 | .539 | .902 | 655 | .543 | .878 |
| 0.6–0.7 | 38 | .616 | .979 | 159 | .622 | .946 |
| 0.7–1.0 | 0 | | | 0 | | |

### Post hoc sensitivity to the L2 penalty

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/4002#issuecomment-8123237221) flagged that the planned L2 penalty could shrink the proximity model too much and make history look helpful when the history counts track the lag. For the nominal planned fits, the weighted squared calibration gaps across the displayed bins sum to .019245 for proximity and .016516 for history using the actual nested weights. Their difference is .002729, about 39% of the Brier gain in magnitude. This binned comparison describes miscalibration and cannot isolate the effect of the penalty.

We refit both broad logistic models with the reviewer's near-zero L2 penalty of `0.00001` in place of `0.01`. Cohorts, features, unpenalized intercepts, training and held folds, weights and scoring were identical. We chose the penalty after seeing the original scores. Only the broad Brier comparison was refit in this check.

| Follower clock shift | B starts | Proximity Brier | With history | Gain [95% interval] |
| --- | ---: | ---: | ---: | --- |
| −0.10 s | 9,845 | .035814 | .030682 | .005132 [.003296, .006968] |
| 0 s | 9,852 | .035336 | .030223 | .005114 [.003012, .007215] |
| +0.10 s | 9,831 | .035043 | .030037 | .005007 [.002688, .007325] |

At the nominal clock, the Brier gain was about 26% smaller with the weaker penalty and remained positive in each fold (.004751, .004627, .007039 and .004038). Both models improved substantially with weaker shrinkage, especially proximity. The nominal binned calibration gaps fell to .000046 and .000533, respectively. The remaining Brier gain is relative to this specific proximity model and could still reflect history features proxying for aspects of lag its design misses.

The candidate pool uses manually segmented questions. Game labels were assigned by coders who heard the speech. Different-game pairs can still be relevant in ordinary conversation. The uncertainty intervals use four held components that separate participants and maps within one previously studied corpus. To evaluate recovery beyond proximity on a wider scale, assemble independently double-coded human data with more genuine replies to older questions and a separately validated onset clock. This experiment does not test whale responses.

## Source and replay

[S1533M](../../SOURCES.md#s1533m-map-task-dialogues), Anderson et al. (1991), prepared for NXT v2.2 by Jean Carletta, Amy Isard and Colin Matheson. Use the CC BY-SA 4.0 annotation ZIP, SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`. The scorer checks the hash and the archived license heading and reads no transcript words. All 128 dialogues and 16 participant quartets are reused. Analysis was performed locally before a public Draft.

Tested with CPython 3.11.9, NumPy 1.26.4, SciPy 1.16.2 and lxml 6.0.2 for the checker. The separate lxml reader rebuilds the annotation links, onsets, candidate cohorts, labels and features at all three clocks. Independent BFGS refits check the chosen rank and broad Brier scores against the L-BFGS-B fits. Use `--cases PRIVATE_JSON` on the scorer to keep a private miss and exclusion ledger, and on the checker to verify the same ledger. Without it both commands print aggregates. No original annotations or case rows are included here.

```text
python -I -X utf8 experiments/recheck-hcrc-reply-link-retrieval/score.py MAP_TASK_ZIP
python -I -X utf8 experiments/recheck-hcrc-reply-link-retrieval/check.py MAP_TASK_ZIP
```

Add `--broad-penalty-sensitivity` to either command to also emit the post hoc refits under `broad_penalty_sensitivity` at each clock shift. The checker independently refits those models using BFGS.
