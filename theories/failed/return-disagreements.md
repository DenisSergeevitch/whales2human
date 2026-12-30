# The other call's tempo won 7 of 33 disagreements about the next start

> **Correction, 29 December 2026 · [#4686](https://github.com/DenisSergeevitch/whales2human/pull/4686).** [The refit after tag-off](../../experiments/return-tag-off/README.md) uses 100 training examples. All 82 test cases and all 33 disagreements remain. On those 33 the equal-date loss is now .16497 for tempo and .07920 for progress. The prediction still fails. A [bound after review](../../experiments/return-tag-off/step.md) covers other common adjustments. The original results follow for comparison.

T02 · [#3504](https://github.com/DenisSergeevitch/whales2human/pull/3504) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [Plan before scoring](https://github.com/raphaelorlev/whales2human/blob/8bb2a80a15281298083a06a95ab26acea2e5bd1a/experiments/return-disagreements/plan.md)

**Retire this tempo prediction.** On eight dates off Dominica we could score 82 returns to a marked voice. Two clues gave opposite predictions 33 times. The tempo of the other call made the smaller error 7 times. How far the focal voice had already got when the other began won 26. A rule that always lowered the probability of an early return would have picked the right direction 25 times.

## Two clocks, one target

B is the local label for the tag wearer. A is the next marked call, from a different label. Keep the first following B fixed. At one second from A's start, will B start again by second three? The score is conditional on a B return after second one and by second eight. We cannot tell from a missing row that a whale fell silent.

The [original forecast](target-clock.md) used the time since B started and the number of recent starts. We fit those four history cells on the original 103 cases only. Compare two fixed changes to that probability.

- **Tempo** raises it by .10 if A reached five clicks in under half a second and lowers it by .10 otherwise.
- **Progress** raises it by .10 if B's fifth mark had already arrived strictly before A's first mark and lowers it by .10 otherwise. Both use A's onset. This rule needs no later A click.

[The earlier comparison](https://github.com/raphaelorlev/whales2human/blob/522cf8f2f5fc8a08dea16069675a56ebf2f27afd/experiments/target-clock-bouts/README.md) suggested the second rule after seeing the training cases. Its two errors were nearly equal. We knew the original May tempo scores. These are different dates from training, all previously studied.

## Where the forecasts differ

Early returns and the three losses below refer only to disagreements. A smaller squared probability error (Brier loss) is better. A win means a smaller error on the same return. The adjustment need not put the probability above .5.

| Date | Scored | Disagree | Early | Tempo wins | History | Tempo | Progress |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 Apr 2015 | 13 | 3 | 0 | 0 | .01778 | .05444 | .00111 |
| 7 Apr 2015 | 5 | 2 | 0 | 0 | .08507 | .15340 | .03674 |
| 10 Apr 2015 | 22 | 11 | 3 | 4 | .10401 | .13261 | .09542 |
| 24 Apr 2016 | 5 | 5 | 1 | 1 | .15308 | .19237 | .13380 |
| 12 May 2016 | 5 | 0 | — | — | — | — | — |
| 13 May 2016 | 2 | 2 | 0 | 0 | .08507 | .15340 | .03674 |
| 20 May 2018 | 23 | 10 | 4 | 2 | .21334 | .28296 | .16372 |
| 23 May 2018 | 7 | 0 | — | — | — | — | — |
| **Equal dates** | **82** | **33** | **8** | **7** | **.10973** | **.16153** | **.07792** |

The mean advantage of tempo over progress was **−.08361**, with −.07649 on later S01 and −.11924 in May. All six contributing dates went against the prediction. All 64 ways of swapping the two methods on whole dates reached at least the observed advantage, against a minimum possible upper fraction of 1/64. This comparison assumes interchangeable methods by date. Dates can share animals. No population interval follows.

- Removing any one date gave −.09290 to −.07649. Weighting each disagreement equally gave .18264 loss for tempo and .10624 for progress.
- Excluding triples with a mark within 2 ms of another row left 22 disagreements on four dates, advantage −.06188. Requiring a B fifth mark over 4 ms from A's onset left 25 on five dates, −.08909. Using whole recordings gave −.08361. Removing 1 April, adjacent to the last training date, gave −.08967.
- Across **all 82**, equal-date losses were .11884 for history, .14674 for tempo, .10866 for progress. Rotating A's flags within conversation, recording and history cell could move 20 flags. Only 15 cases belonged to groups with variable scores. One third of all rotation combinations did at least as well as observed. [Detailed results](../../experiments/return-disagreements/output.txt) · [Chance guide](../current/chance-summary.md)

**Two examples** from 10 April, CSV header counted as row 1. In `sw100b001_131` rows 2968 → 2969 → 2970, A reached five at 310 ms. B had yet to reach five when A began and returned 4.58 s later. Progress won. In `sw100b002` rows 3054 → 3055 → 3056, B's fifth mark preceded A by 2.85 s. A reached five at 791 ms and B returned 5.54 s later. Tempo won.

## Would it help just to lower the probability?

**Post hoc.** Only 13 of 82 returns were early, against 34 of 103 in training. We [added two comparisons](../../experiments/return-disagreements/after.md) after seeing this.

| Equal-date loss | Always subtract .10 | Use only the time since B started for the adjustment | Use B's actual progress |
| --- | ---: | ---: | ---: |
| All 82 | **.09183** | .09500 | .10866 |
| Original 33 disagreements | .09025 | .07931 | **.07792** |

The time rule raises the forecast after .8801 s, the median span to click five in 100 training anchors with a fifth mark. On all 82, always subtracting .10 beat progress after every single-date deletion. Weighting each case equally put the time rule first (.10726 vs .11228 for always subtracting and .12001 for progress). On the disagreements, tempo raised the estimate in 20 cases with one early return. Progress raised it in the other 13 with seven early returns. **Beating tempo here does not establish a reliable advantage for B's fifth click.** [Breakdown and omissions](../../experiments/return-disagreements/calibration.txt)

## Coverage and limits

Of 179 focal anchors on later S01, 73 lacked an immediate other label, two missed the age window, six lacked A5 in time, 16 lacked an observed return and four failed the competing-tag check. Of 78 triples, 26 returns had already begun. In May, 10 of 23 sheets were omitted for missing labels or disputed sources. The remaining 189 anchors lost 100, four, 42 and three at the first four steps. Ten of the 40 returns had begun. The fifth mark of the anchor was unavailable on eight scored examples. No disagreement was resolved by substituting another return.

[Sharma et al., Project CETI and DSWP (S01)](../../SOURCES.md#s01-dominica-dialogues) supplied the dialogue table. [Assayag, Gero, Paradise and Diamant (S19A)](../../SOURCES.md#s19a-retagged-deployment) provided conversation boundaries for the same recordings. Eight distant matches were all in training. [Gubnitsky, Mevorach, Gero, Gruber and Diamant (S04)](../../SOURCES.md#s04-may-recordings) supplied the May worksheets. The [plan](../../experiments/return-disagreements/plan.md) lists tags, date overlap and exact screens. Each date has one scored view. TBB occurs in both training and the later recordings.

Local labels can pool animals, and adjacent triples can share a call. Eligibility and whole-sheet labels are retrospective. Recording a click does not show that another whale heard it. No conclusion about hearing or the absence of a response follows. On new synchronized pairs, calibrate the expected rate of early returns on separate encounters first. Establish both sources and direct arrival, then compare tempo with elapsed time and the recipient's earlier movement.

[Inputs and replay](../../experiments/README.md#opposite-forecasts-of-a-return) · [Scorer](../../experiments/return-disagreements/score.py) · [Independent check](../../experiments/return-disagreements/check.py). A different Codex agent reconstructed consecutive focal pairs from the plan and source files. Both implementations agree on 103 training cases, all eight date counts, the 33 disagreements, losses, date swaps, omissions and rotation tail.
