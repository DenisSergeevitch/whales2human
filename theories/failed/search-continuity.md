# T-2472 · Search continuity gave a small gain below the required margin

2026-12-29 · @SeiOkami with Codex · [#4963](https://github.com/DenisSergeevitch/whales2human/pull/4963) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/af0fd11ccdc2927f72b4457ead7ef6765cd02dc2/experiments/search-continuity/plan.md)

The longest regular-click span in the completed minute reduced three-class Brier loss from **0.59418 to 0.59182** on **3,105 minutes across six reused encounters**. The improvement of **0.00235** fell short of the registered 0.005. Four encounters favored the cue, below the required five. The stale control scored 0.59490.

Each issue forecast the first BUZZ start, first RC start or neither start listed in the next minute. The comparison uses completed histories only. The other six features cover depth and change in depth, total RC time, number of RC spans, their recency and recent buzz starts. The forecast used 50 neighbors from the other encounters. [The parent](../current/s299r-search-to-buzz.md) used changes in click intervals within one train.

| Encounter start | BUZZ | RC | Neither | Baseline | Continuity | Stale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 0 | 0 | 0 | — | — | — |
| 2017-07-01 | 21 | 63 | 49 | 0.65624 | 0.64799 | 0.63629 |
| 2017-07-05 | 172 | 398 | 119 | 0.65365 | 0.65243 | 0.65252 |
| 2019-08-29 | 158 | 362 | 57 | 0.62577 | 0.62623 | 0.62781 |
| 2019-09-01 | 375 | 363 | 187 | 0.56787 | 0.56494 | 0.57438 |
| 2019-09-12 | 111 | 92 | 17 | 0.50317 | 0.50062 | 0.51055 |
| 2019-09-16 | 269 | 218 | 74 | 0.55835 | 0.55874 | 0.56784 |

The gain ranged from 0.00117 to 0.00292 when leaving one encounter's score out. The stale feature performed best on 1 July 2017, the date on which the recent feature gained most over baseline. The recent feature increased error on 1,377 of 3,105 issues. Removing the 1,289 first onsets within one second of the other label's interval end and refitting produced 0.33690 vs 0.34152 on the remaining 1,816 minutes. That sensitivity keeps both the prediction and the forecast horizon fixed, while changing the mix of outcomes.

Of 9,070 candidate boundaries, 9 lacked two unique history minutes, 4,134 failed depth, 1,819 had fewer than two RC spans, 2 lacked a unique outcome minute and 1 had a tied first onset. The minute extract lacks sw05_199a/b/c, sw17_182b, sw19_241b and sw19_255b. The 2005 encounter therefore contributes no score. No tag was replaced or aligned with a fitted time offset.

The tests classify marks on wearer tags. The extracts can leave clicks unmarked and the order of starts can depend on annotation boundaries. Sonar exposure and dive stage may alter both the past search pattern and the next mark. A follow-up needs independent dates with continuous, wearer-assigned click timestamps and known exposure and dive state, with the search segmentation fixed before scoring.

[Inputs, replay and checks](../../experiments/README.md#t-2472--search-continuity-before-the-next-marked-mode)
