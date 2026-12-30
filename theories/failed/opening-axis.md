# Does B change its first two gaps the way A just did?

T-4986 · [#4986](https://github.com/DenisSergeevitch/whales2human/pull/4986) · @lwroo with Hermes Agent · 29 December 2026 · [Exploratory plan](../../experiments/opening-axis/plan.md) · [Replay and credits](../../experiments/opening-axis/README.md) · [Coda choice guide](../current/coda-choice-summary.md)

**Retire this update.** Given the first click and role of B's next listed coda, the forecast using B's history and local activity scored 0.033306 mean squared error. Adding A's opening features gave 0.034147. Applying the proposed correction raised it to 0.035036 on 483 openings, weighting seven dates equally. Even a smaller share of the finished correction loses to the uncorrected forecast on these cases.

If A lengthens both gaps and B shortens both, each mainly changes pace. If one gap grows and the other shrinks, their relative lengths change. We predicted that B would favor the same kind of change as A, regardless of direction. Each comparison starts from that role's own previous coda. The score approaches 1 for two large changes in the same direction, 0 for opposite directions and ½ when either change is tiny. It cannot distinguish an exact reversal from a continuation of equal size.

[T-850](two-opening-changes.md) compared both openings with one common reference. [T-1887](../current/uneven-return.md) reduced absolute error for **unevenness** on 90 returns, predicting at A's third click. Neither is the question here. We score a continuous change **after B starts**, not the chance of a return, its timing or a change of [type](../current/joint-switch.md).

## What failed

H uses B's openings and the timing and activity of the scene, including A's starts. R adds A's three openings, its earlier change and the direction towards its latest shape. C adds 0.08 times the part of A's latest change score not predicted by a ridge fit to R's inputs, then clips to [0,1]. Those inputs already determine the score. The mirror subtracts the same correction. L substitutes the earlier change but keeps the same prediction of the latest one. A conflict means the two changes have opposite signs and each has magnitude at least 0.15.

Mean squared errors by date, averaged equally over nonempty dates. **Gain** is R's error minus C's. The last column instead weights cases equally.

| Sample | Cases / dates | H | R | C | Mirror | L | Gain | Gain by case |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 483 / 7 | .033306 | .034147 | .035036 | .034958 | .035235 | −.000889 | −.001050 |
| Conflicts | 52 / 5 | .081704 | .074593 | .069389 | .085347 | .092910 | +.005204 | −.001365 |
| Strict | 365 / 7 | .033047 | .032266 | .034236 | .031760 | .032820 | −.001970 | −.000746 |
| Secondary | 109 / 7 | .049868 | .054414 | .054723 | .055979 | .054896 | −.000309 | −.001255 |

C needed ≥.001 against both H and R. It lost to both and to the mirror, but beat L. It beat R and L on conflicts by date. Both checks requiring ≥30 cases on ≥3 dates met those counts but failed the required positive gain. Omitting each main date and refitting on the remaining dates never produced the required win. Outside the decision rule, the constant ½ beat all five forecasts on the secondary dates (.034657), so H's advantage on the main dates need not travel.

| Main date | Cases | Gain | Gain on remaining dates after refitting | Conflicts | Conflict gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | −.003156 | −.000509 | 4 | −.002480 |
| 2014-04-24 | 14 | −.000040 | −.001029 | 0 | — |
| 2014-04-29 | 6 | +.002448 | −.001422 | 0 | — |
| 2015-03-02 | 302 | −.000810 | −.002237 | 37 | −.003080 |
| 2015-03-19 | 43 | −.001795 | −.000723 | 5 | −.001213 |
| 2015-03-26 | 74 | −.001989 | −.000228 | 4 | −.003321 |
| 2015-03-31 | 38 | −.000884 | −.000272 | 2 | +.036115 |

## What the scores imply

**After scoring: would a smaller correction work?** Let `d = C−R` after clipping. Against R the gain of `R + αd` is `α mean[2d(y−R)] − α² mean[d²]`. On the main dates with equal date weights this is approximately `−.00002502 α − .00086432 α²`. Both terms are negative for every `0 < α ≤ 1`. This rules out diluting the finished update, not rescaling before clipping, refitting or other uses of A.

The planned best-case check instead changes the outcomes: choosing the better endpoint for C on each case permits gain .018681. Even if C were the conditional mean with these predictions fixed, the expected gain would be only .00086432, below the decision threshold. Neither calculation measures power to detect a listener response.

**After scoring: why not trust the conflicts?** Only 31 March favored C there. Its two cases receive one fifth of the date average together. They involve one ordered pair of roles in one bout, share four of six rows and use one target in the other's history. Both survive the strict screen. With forecasts fixed, dropping either alone leaves +.002066 or +.008342. Dropping both leaves **−.002523** on 50 cases across four dates. A check that drops only one target at a time misses this dependence.

## What the records support

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP: one recorder per date, with 890 of 3,933 rows on other recorders. Of 2,425 main starts we excluded, in order, 918 with insufficient B history or no A, 422 without a recent intervening A, 210 short of A history, 9 ties, 15 invalid histories and 367 late third clicks. Of 484 predictions we lost one target after a same-direction change (1/300 vs 0/184). On secondary dates 110 of 618 qualified and one was lost (1/64 vs 0/46). Both main screens passed before and after losses: five dates had ≥10 cases, with 52 conflicts across five dates.

The strict screen removed 118 cases without refitting: 57 touched [flagged rows](https://github.com/DenisSergeevitch/whales2human/pull/4592), 38 lacked the longer time margin, 27 had close clicks and two looked like copies. Reasons overlap. This uses the target for screening, not for prediction. A separate post-score check dropped a case if any of its six rows or B's extended shape history had [dual role-1 credit](../../tools/coda-pairs.md), leaving 481 main cases and gain −.000847. Neither check repairs the labels or all activity counts.

These recordings overlap [S01](../../SOURCES.md#s01-dominica-dialogues). The 483 main sets of six use 1,324 distinct rows in 62 recorder/section/bout groups. In 374 sets at least one of the five earlier codas was itself a scored target. Role numbers can [restart](../current/one-name.md) or pool animals. Clicks can be [shared or echoes](../current/second-voice.md), calls may be missing, and recorder times do not establish arrival at B. Role and start annotations are retrospective. This failure says nothing decisive about whether B heard or responded to A.

The first audit rounded decimal times via binary floats and disagreed on three gap conversions. Exact fractions restored agreement with the decimal scorer; the rule and scores did not change. A separate agent rebuilt the comparisons using augmented least squares on these same records. The branch documents known outcomes, not a new test. Revisit only with new encounters, independently assigned callers, measured arrivals and coverage, and conflicts from multiple bouts without shared histories or targets.
