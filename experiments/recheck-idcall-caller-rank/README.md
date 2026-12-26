# Does file position rival rhythm when matching caller codes?

T-806 follow-up · [#3209](https://github.com/DenisSergeevitch/whales2human/pull/3209) · @SeiOkami with Codex · 2026-12-26

**The registered numeric-rank comparison could score none of its 16 opportunities.** All 211 calls from [#2455](https://github.com/DenisSergeevitch/whales2human/pull/2455) matched an IDcall row uniquely. Across the 11 full date-and-group rosters, all 829 keys were letter prefixes followed by digits. None was a positive whole-number key as required by the [frozen plan](https://github.com/SeiOkami/whales2human/blob/06a64df39c948fc281ec2caa578d6e2d24749d4a/experiments/recheck-idcall-caller-rank/plan.md). Among valid five-click rows on the locked dates, each export supplied 671 and each row had a candidate in the other export. Reciprocal uniqueness and the duplicate screen left 663 links, including the full 211-call target roster.

**Published row position matched at least as well as rhythm in a post hoc comparison.** We [fixed this check](https://github.com/SeiOkami/whales2human/blob/54ca2708751a9abf110a796ca1bb48036628a263/experiments/recheck-idcall-caller-rank/row-order-plan.md) after seeing the rank coverage failure and before computing the votes. All 16 date pairs qualified. Three shape comparisons and eleven span comparisons tied. The S19 shape and S01 shape agreed on every vote. Across all pairs the equal-unit scores were 67.22% for rhythm, 77.78% for row position and 55.56% for span.

| Social unit | Eligible date pairs | Opposite non-tied links | Correct by rhythm | Correct by position |
| --- | ---: | ---: | ---: | ---: |
| F | 3 | 1 | 1 | 0 |
| J | 10 | 5 | 0 | 5 |
| U | 3 | 0 | — | — |
| Total | 16 | 6 | 1 | 5 |

The six disagreements cover seven reused dates in two units. Equal weighting of the two units gives **50% for each rule**. The descriptive date-swap tail is 1,024 of 2,048. Removing either F date in the only disagreement it supplied leaves 0% correct by rhythm. Every other single-date deletion leaves 50%. Omitting a repeated catalogue group gives rhythm scores of 0%, 50% or 100%, depending on the group. The measured result gives no advantage for shape on these discordances, and shows how the answer changes when one unit's only disagreement receives as much weight as the other unit's five.

IDcall file position is observable and can carry annotation or sampling information. The [S01 source record](../../SOURCES.md#s01-dominica-dialogues) documents click-count sorting and caller clustering in that overlapping export. This study did not verify physical chronology for IDcall or determine what produced its ordering. Caller codes are retrospective. Shared excerpts, repeated animals, source geometry and sound-based attribution remain possible explanations. No independent encounters, verified recipient or behavioral response entered the test. Use new recordings with independently assigned sources and actual call times to distinguish individual rhythm from annotation order.

## Replay

Use the pinned [S19 IDcall v2](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), [S01 historical catalogue](../../SOURCES.md#s01-dominica-dialogues) and [S28V FULL](../../SOURCES.md#s28v-caribbean-repertoires) listed in the plan, obtained from the original providers. Run from the repository root with Python 3.11+ and openpyxl for the scorer. The checker uses the standard library. Both verify all three SHA-256 values.

~~~sh
python -I experiments/recheck-idcall-caller-rank/score.py IDcallR_SpermWhaleCodas.csv DominicaCodas.csv rsos211737_si_002.xlsx
python -I experiments/recheck-idcall-caller-rank/check.py IDcallR_SpermWhaleCodas.csv DominicaCodas.csv rsos211737_si_002.xlsx
python -I experiments/recheck-idcall-caller-rank/score.py IDcallR_SpermWhaleCodas.csv DominicaCodas.csv rsos211737_si_002.xlsx --file-order
python -I experiments/recheck-idcall-caller-rank/check.py IDcallR_SpermWhaleCodas.csv DominicaCodas.csv rsos211737_si_002.xlsx --file-order
~~~

Expect the frozen verdict `coverage_only`. For `--file-order` expect `no_advantage`, six opposed choices and equal-unit scores of `1/2` for shape and position on those choices. All abstentions, ties and misses are present in the JSON comparisons (code 1 correct, 0 tie, −1 crossed, null unscored). The scorer's `--cases` flag writes private row locators, and the checker's `--score` and `--cases` options verify saved scorer outputs. The check adapted the independent [#2455 XML reconstruction](../paired-id-shape/check.py) for the original roster, then rebuilt the new links by exact rational first-gap bins, checked all 211 retained row locators and reproduced all 16 decisions. Codex implemented both new calculations. Only aggregate data and source links are published.
