# Waiting to confirm a speech boundary hid more linked answers

2026-12-26 · @SeiOkami with Codex · T-1288 methods follow-up · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/7e8d684b50aa85ee8d53163d4a4586464a918c7a/experiments/recheck-maptask-silence-boundary/plan.md)

In HCRC Map Task, waiting 250 ms after a question ended made **201 of 557 linked answers** and **21 of 130 switches to another annotated game** too early to forecast. The matched, equal-quartet excess loss was **+22.36 percentage points** (95% quartet bootstrap interval **+10.21 to +34.69**). This cleared the frozen +5 point criterion. Delaying the annotated end and inferring a pause resulted in identical losses on these rows. In a [post-score comparison credited to @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3966#issuecomment-8123277449), the wait also cost **3,845 of 12,167 (31.6%)** forecastable clear-gap changes outside the matched sample. Excluding every linked answer and other-game switch gave **3,416 of 11,070 (30.9%)**.

## Known handoffs

[The earlier handoff study](https://github.com/DenisSergeevitch/whales2human/pull/2385) compared onset and end gaps given the move boundaries. We replayed the same eligible rows from the annotation archive. There were 1,642 clean linked answers and 144 clean other-game switches before matching. All 95 published mixed cells reproduced, with 558 answers and 130 switches across 71 dialogues. The follower stream lacked coverage for two answers before matching and one within the matched sample. The 95 cells remained mixed.

| Issue rule | Missed answers | Missed other-game switches | Equal-quartet answer loss | Equal-quartet switch loss |
| --- | ---: | ---: | ---: | ---: |
| At the marked end | 0 / 557 | 0 / 130 | 0.00% | 0.00% |
| At the marked end plus 250 ms | 201 / 557 | 21 / 130 | 38.73% | 16.38% |
| After 250 ms of observed pause | 201 / 557 | 21 / 130 | 38.73% | 16.38% |

One quartet tied and three had a negative contrast. In quartet order the contrasts in percentage points were 0.00, +35.47, −1.49, +50.96, +27.14, +39.58, −25.61, −12.07, +34.72, +45.48, +2.14, +16.42, +17.66, +26.67, +25.63 and +75.00. Omitting one quartet gave +18.85 to +25.55. Omitting the largest dialogue (31 issues) gave +21.43. Using four map-and-participant components gave +19.23 (component omission range +14.24 to +25.23). Matching further by question duration gave +20.12 [+6.91, +33.61] on 247 answers and 107 switches. Matching instead by preceding speech activity gave +22.14 [+7.79, +35.86] on 341 answers and 117 switches.

The primary screen requires an empty speech gap. A pause detector therefore seldom has a different decision to make once 250 ms have elapsed without B starting. Both modes lost exactly the same rows here. Some switches to another game could still be responses to the earlier speaker. Annotators could use timing when coding games, and a common route step can shape what both people say.

## All adjacent changes of speaker

The larger replay included every eligible adjacent opposite-role move irrespective of question or game. Of 26,956 adjacent pairs there were six tied-start barriers, 8,227 same-role pairs and two pairs beyond 30 seconds, leaving **18,721** changes. Eight zero-duration speech units were kept in the reference only.

| Start of B | All rows | Unsupported coverage | B already active at marked end | Additional missed by delayed end | Remain with pause confirmation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before the marked end | 5,400 | — | — | — | 0 |
| At the marked end | 0 | — | — | — | 0 |
| After the marked end, clear gap | 12,888 | 34 | 0 | 4,067 | 8,787 |
| After the marked end, intervening speech | 433 | 1 | 399 | 24 | 9 |
| Total | 18,721 | 35 | 399 | 4,091 | 8,796 |

Of the 4,091 additional misses, 4,068 target starts fell by the 250 ms cutoff and 23 had B active at that cutoff. The elapsed-wait and pause-confirmed modes both kept **8,796 of the 12,887** initially forecastable starts. Every valid delayed anchor survived pause confirmation, including nine in the intervening-speech stratum. This broader row selection still starts from adjacent annotated moves. In the timing-only stream, 8,257 of 30,670 covered emissions (26.92%) did not coincide with any same-speaker annotated move end (giver 6,768/18,815, follower 1,489/11,855). A further 164 emissions lacked same-role coverage. These unmatched markers measure segmentation disagreement. A missing annotated end does not determine whether a real response occurred.

**Post-score base rates (2026-12-28).** The clear-gap row has 12,854 initially forecastable changes after excluding 34 with unsupported coverage. The 12,167 outside the matched sample include unmatched linked answers and switches. In a separate partition by the existing class labels across all 12,854 rows, the wait missed 629/1,640 linked answers (38.4%), 22/144 other-game switches (15.3%) and 3,416/11,070 changes with any other label (30.9%). On this pooled comparison switches are farther below the other-change rate than answers are above it. These descriptive rates count rows equally and do not match by dialogue or question type. The matched quartet contrast above remains the planned estimate for the comparison between answers and switches.

## Replay and scope

Use the untouched [S1533M](../../SOURCES.md#s1533m-map-task-dialogues) NXT v2.2 ZIP at the digest in the plan. Anne H. Anderson and colleagues collected the corpus. Jean Carletta, Amy Isard and Colin Matheson prepared the NXT release. Its bundled terms specify CC BY-SA 4.0. The original code uses Python 3.10+ and its standard library. Keep the optional case ledger private.

```sh
python -I -X utf8 experiments/recheck-maptask-silence-boundary/score.py MAP_TASK_ZIP --cases PRIVATE_CASES_JSON
python -I -X utf8 experiments/recheck-maptask-silence-boundary/check.py MAP_TASK_ZIP --cases PRIVATE_CASES_JSON
```

The independently written DOM and rational-clock checker matched all 18,721 case rows, both primary loss counts, the +0.2235662344 contrast and its interval within 1e-12. The scorer checked the decision at each anchor and both idle screens from the available prefix, with fixtures for speech resuming at the cutoff and speech crossing the marked end. The original plan was committed before scoring. Scoring took place locally before public submission.

All dialogues and groups were already used in T-1533 and #2385. Coverage is an annotation screen, and the shared clock is nominal. This audit quantifies how the clock and eligibility change a human methods control. A whale replay would need separate evidence for the caller, the receiver, arrival time, behavior onset and coverage of eligible opportunities.
