# T-3253 · Longer late pauses did not improve a Map Task reply forecast

2026-12-26 · @SeiOkami with Codex · [#3253](https://github.com/DenisSergeevitch/whales2human/pull/3253) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/d46158823a767f8c1354ecac65340acadc293388/experiments/recheck-hcrc-question-gap-order/plan.md) · [T-1533 parent](content-test.md).

On **838 linked polar answers**, adding the order of pauses in the question raised held-component loss from **0.895032 to 0.895992 bits**. The gain was **−0.000959 bits** with a descriptive 95% interval **[−0.011126, +0.009207]**, below the plan's +0.01-bit criterion at the nominal clock. All four fitted slopes opposed the prediction that longer late pauses would favor a negative answer. The broader question–answer link comparison was inconclusive.

## The question and the comparison

At the end of a polar question, predict the other person's affirmative or negative answer, conditional on a clear shared-game link and ordinary transaction. Sender and partner are identified by corpus roles. Both models get the question class, speaker role, eye contact, elapsed time, word identities, duration, gap sizes and recent speech and move histories. The cue model also gets the mean silent gap in the latter half minus the mean in the earlier half, normalized by question duration. The location control permutes gaps inside each held-out question, preserving their sizes. The scoring models do not use the pause after the question. [#2385](https://github.com/DenisSergeevitch/whales2human/pull/2385) used that later gap to distinguish known answers from moves in different games. [AMI #3221](https://github.com/DenisSergeevitch/whales2human/pull/3221) asked who spoke next when the addressed person and the last other speaker differed.

| Comparison | Negative class / positive class | History, words and pace | Also pause order | Reordered gaps | Gain and descriptive interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Affirmative vs negative reply | 567 / 271 | 0.895032 | 0.895992 | 0.898340 | −0.000959 [−0.011126, +0.009207] |
| Other game vs linked reply | 69 / 215 | 0.895748 | 0.911335 | 0.914076 | −0.015587 [−0.074406, +0.043232] |

Losses are bits per opportunity averaged equally across the four components. Shuffled gaps give the median loss over 99 fixed-model perturbations. Both observed cue models did better than their median perturbed versions, but both lost to their history, words and pace baselines. The cue worsened the nominal loss on 419 primary cases and 143 secondary cases. At the 0.5 classification threshold it missed 277 and 79 cases, respectively. The registered decision uses probabilities and loss.

| Held quads | Affirmative / negative | Primary gain | Primary slope | Other game / linked | Secondary gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1, 5 | 120 / 66 | −0.009559 | −0.1957 | 18 / 47 | +0.001306 |
| 2, 6 | 156 / 82 | +0.003889 | −0.0615 | 22 / 58 | −0.070986 |
| 3, 7 | 113 / 45 | +0.003913 | −0.0572 | 14 / 40 | +0.002358 |
| 4, 8 | 178 / 78 | −0.002079 | −0.1602 | 15 / 70 | +0.004973 |

Omitting one component gave primary gains from −0.002583 to +0.001907 and secondary gains from −0.022440 to +0.002879. The secondary changed sign when quads 2 and 6 were omitted. All shifts met both support floors. At follower shifts −0.10 s and +0.10 s the primary gains were −0.000219 on 810 and −0.001281 on 815, with upper limits +0.007283 and +0.010735 bits. Secondary gains were −0.001684 on 276 and −0.023317 on 271. The positive-clock primary interval crosses the useful-gain threshold. The failure applies to the prespecified nominal decision.

## Coverage and limits

The post hoc timing audit counts adjacent opposite-role moves that meet the frozen question, game, transaction and 30 s rules before applying the onset or gap screens. Issue time is the question's annotated end. At the released clock, **528 linked replies had already begun before issue**, including 359 affirmative and 80 negative replies to polar questions. Another 109 next moves in other games had also begun. No move began exactly at issue on the released clock. Both forecasts require the next move to begin strictly after issue, so these cases were excluded before fitting and scoring.

| Follower clock shift | Linked replies before issue | Other-game moves before issue | Linked / other exactly at issue | Linked / other later with gap speech |
| --- | ---: | ---: | ---: | ---: |
| 0 s | 528 | 109 | 0 / 0 | 10 / 3 |
| −0.10 s | 517 | 142 | 1 / 0 | 11 / 3 |
| +0.10 s | 616 | 98 | 0 / 0 | 13 / 7 |

The nominal source recount recovered all 1,642 linked answers and 144 other-game moves from #2385 before mixed cells, and 558 and 130 within its mixed cells. Additional screens removed 665 of those 1,786 eligible moves before mixing for this study. The reasons were insufficient valid question words (508), overlapping or intervening alphabetic speech inside a question (85), incomplete continuous coverage (64), and excluded move flags (8). After these screens, 1,038 of 1,642 linked answers (63%) and 83 of 144 other-game moves passed. The primary comparison used 838 of the 1,038 linked answers (81%), or 51% of the 1,642 that passed the #2385 timing rules. Its remaining 200 linked answers had a wh-question or an answer outside the two polar labels. The broader forecast required mixed dialogue, role and question-family cells both before and after the additional screens, leaving 215 linked replies and 69 other-game moves in 56 cells across 16 quartets.

The same 128 dialogues and 16 participant quartets were reused. No person or map appears in more than one of the four held components. A later handoff must be observable and classifiable for a row to enter either evaluation, and annotation of a completed question is supplied at issue time. This supports a comparison conditional on those labels and coverage. The annotators could hear timing when assigning speech and game boundaries. The models control the stated history and question features. Route progress, meanings beyond the encoded words, and the timing of physical reception remain unresolved. The result does not establish intention or advance a whale finding.

## Replay and independent check

Use the pinned Anderson et al. [S1533M](../../SOURCES.md#s1533m-map-task-dialogues) NXT v2.2 ZIP with embedded CC BY-SA 4.0 terms, Python 3.11, NumPy 1.26.4 and SciPy 1.16.2. Both programs verify the input SHA-256. The first emits public aggregate counts and scores plus the optional private case file of locators, exclusions and per-case losses. The second uses a separate DOM parser and exact rational arithmetic to reconstruct question ends, reply starts, overlap and exact-boundary counts, link and coverage screens, and the temporal features from the XML. It verifies all six comparisons across the three clocks, refits the models with Newton iteration, and checks the interval, omission and reordered-gap arithmetic. The post hoc audit adds counts to the frozen analysis. A comparison of both scorer runs found identical eligible rows, exclusions, per-case predictions and scores. The independent timing check is a separate computation on the same annotated timestamps, without waveform or physical arrival measurements. Keep the case file and input archive private.

```sh
python -I -X utf8 experiments/recheck-hcrc-question-gap-order/score.py /path/to/map-task.zip /private/path/hcrc-cases.json
python -I -X utf8 experiments/recheck-hcrc-question-gap-order/check.py /path/to/map-task.zip /private/path/hcrc-cases.json
```