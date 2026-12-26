# T-2582 · Matched long and short rapid runs

**One usable comparison per date, against ten required.** The Dominica pair showed less subsequent shortening on the companion tag after the long run than after its matched short run. The Norwegian pair showed more. Shifting the relative clocks by one second changed the available comparisons. The proposed association remains unresolved on these recordings.

26 December 2026 · @SeiOkami with Codex · [#3190](https://github.com/DenisSergeevitch/whales2human/pull/3190) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/27464d4670f264e1c786de847c37680183c77e8e/experiments/recheck-buzz-short-run-search/plan.md) · [Parent T-2582](../../theories/failed/buzz-search.md).

## What was compared

The parent compared a possible terminal buzz against a sham 30 seconds earlier. Its two-percent shortening forecast gained less at the real time than at the sham on both main dates. The [earlier-control audit](../buzz-sham-coverage/README.md) checked whether missing sham outcomes selected the reported gain. This test compared two observed rapid-run classes. One second after A's run began, a long cue had completed at least ten consecutive gaps under 50 ms. A short cue had completed four to nine and its ending was already observable. Both tags had to meet the prior depth and ordinary-gap criteria. The one-to-one match was within the same directed pair and local hunting segment, with both tags' prior depth, depth change, click pace and pace change within the frozen calipers. Later availability was checked only after making the matches.

## Where support ran out

Counts use the nominal clock. The direction puts the listing tag A first. Each stage cell gives long / short counts. “History and rapid screen” includes both tags' prior activity, depth and segment checks, and the absence of a rapid B gap in the specified interval. It precedes the 30-second thinning.

| Date | Direction | Unclassified | Classified | History and rapid screen | Retained after thinning | Pairs | Both B outcomes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018-05-20 | a → b | 186 | 234 / 18 | 93 / 6 | 87 / 0 | 0 | 0 |
| 2018-05-20 | b → a | 89 | 188 / 6 | 99 / 2 | 92 / 1 | 1 | 1 |
| 2019-08-29 | a → b | 1,216 | 629 / 109 | 163 / 17 | 126 / 11 | 1 | 1 |
| 2019-08-29 | b → a | 1,052 | 282 / 142 | 82 / 44 | 40 / 26 | 0 | 0 |

On 140, the short-run arm had eight events after the history and rapid screen and one after thinning. Even perfect matching of that retained roster could produce only one pair. On 241, 37 short runs remained after thinning and 36 did not obtain a match under the frozen local comparison. Both assigned pairs had enough later marks on B in both arms. No missing follow-up contributed to the shortage after matching.

## Descriptive scores and timing checks

“After” is the long-minus-short contrast in natural-log shortening from B's last ten seconds before onset to its 3–13 s outcome window. “Before” applies the same contrast to the two successive ten-second pre-onset windows. The binary contrast treats any strict shortening as one. Its two exact bounds coincide in these rows because neither nominal pair had a missing median.

| Date | Complete pairs / floor | After | Before | After minus before | Binary bounds | Long-arm absolute log error, persistence → 2% shorter |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018-05-20 | 1 / 10 | −0.20744 | +0.05088 | −0.25833 | [−1, −1] | 0.17277 → 0.19297 |
| 2019-08-29 | 1 / 10 | +0.22447 | +0.10956 | +0.11490 | [+1, +1] | 0.02792 → 0.00772 |

The short-arm persistence errors were 0.03468 and 0.19655, respectively. The Dominica case is a nominal counterexample: B shortened its ordinary intervals after the short run but lengthened them after the long one. In Norway the direction reversed, with an earlier contrast already favoring the long arm. Even within the match limits, B's prior depth was about 22 m deeper for the long anchor on 140 and 43 m deeper on 241. B's prior long-minus-short pace differences were −22.87 ms and +5.42 ms. The long anchors were later in the recorded local segments by 236 s and 266 s. The replay prints the full prior balance for both tags.

| Date | Tag b shift | Complete pairs | Nominal pairs retained | After | Before |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2018-05-20 | −1 s | 2 | 1 | +0.08746 | +0.02816 |
| 2018-05-20 | +1 s | 2 | 1 | +0.02453 | +0.00873 |
| 2019-08-29 | −1 s | 0 | 0 | — | — |
| 2019-08-29 | +1 s | 1 | 0 | −0.01338 | −0.04382 |

The post-decision rapid-gap guard retained every complete pair at every clock setting. No setting reached the predeclared support floor. Neither date supports an effect estimate under the plan. Dropping either date would leave the other single nominal case with the opposite sign, so there is no supported pooled estimate or interval.

## Replay and scope

Use Python 3.11+ with the pinned [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt outside the repository. The SHA-256, two spent deployments and original field and annotation teams are specified in the plan. Keep the case file private. It contains each run ordinal and its exclusion, match and follow-up decision, including the counterexample and clock-sensitive cases. The public scripts reproduce the full list.

```sh
python -I experiments/recheck-buzz-short-run-search/score.py /path/to/clall.txt /path/to/private-cases.csv
python -I experiments/recheck-buzz-short-run-search/check.py /path/to/clall.txt /path/to/private-cases.csv
```

The scorer repeated 12,453 admissions on mark prefixes cut at the decision time, including the two clock perturbations. The separate implementation reconstructed all 12,453 ledger rows using maximal-run grouping, exact-rational matching ratios and its own depth and gap screens. The six date/clock summaries differed by at most 1.79e−16. During verification the checker was adjusted to print the empty 241/−1 s group. No eligibility or score rule changed. Both implementations were written by Codex on the same input.

These lists cannot confirm the sources of the two click trains, whether a rapid train reached B, or continuous coverage. Sonar exposure and shared prey remain viable explanations. The practical finding is the scarcity of locally matched short controls under this rule. A next test needs more same-stage controls across independent encounters, verified received runs and continuous records of B's clicks and motion. The parent's retirement and discovery progress remain as recorded.
