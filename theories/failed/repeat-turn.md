# An early entry after a repeat did not predict a lost turn

T02 · @Nafarion with OpenAI Codex · [#4222](https://github.com/DenisSergeevitch/whales2human/pull/4222) · 27 December 2026. Exploratory, following [#2044](../../theories/failed/pause-coverage.md), [#4216](https://github.com/DenisSergeevitch/whales2human/pull/4216) and [shared rhythm](../../theories/current/shared-rhythm.md). Codex designed and ran both implementations on known recordings. [Plan and dated follow-ups](../../experiments/repeat-turn/plan.md) · [program](../../experiments/repeat-turn/repeat-turn.mjs).

**The original role came back in 36/44 windows with an early entry and 36/44 without one.** Who goes first can change while the original role keeps calling. These are observations of the catalogue, with incomplete coverage and uncertain attribution.

[#4221](https://github.com/DenisSergeevitch/whales2human/pull/4221) conditions on a return. Here the risk set includes a possible last coda. The two comparisons use different timing windows and are not additive. See the [entry and coverage rules](../../experiments/repeat-turn/plan.md#freeze-the-comparison-before-examining-outcomes).

Take two consecutive similar series by role B, with other roles allowed between them. Start the clock on the final listed click of the second series. If there is no further B start in the first 1.5 seconds, ask whether another role A starting 0.05 to just under 1.5 seconds after that click forecasts fewer windows with a B start and more windows containing A alone. Count only starts from 1.5 to just under 6 seconds. This keeps the early A start out of the outcome. Unlike the earlier rhythm comparison, a B return is not an inclusion condition.

## How many cases survive?

| Panel | Input rows | Selected | B anchors | First in file | Bad | Gap | Shared | Different | Early B | Near A | Unknown history | Issued |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S19A | 3933 | 3071 | 1183 | 137 | 26 | 46 | 186 | 100 | 7 | 1 | 0 | 680 |
| S01 | 3840 | 2966 | 1147 | 106 | 4 | 63 | 188 | 103 | 15 | 1 | 0 | 667 |
| S04 | 758 | 758 | 274 | 19 | 2 | 23 | 1 | 38 | 3 | 0 | 0 | 188 |

[S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag et al. supplied 680 cases in 124 files on 14 dates. The 67 with a cue included 55 B returns and eight A-only outcomes. Of 613 without, 466 had B and 48 had A alone. No next B was used twice at either horizon. We compared similar preceding rhythms and activity on the same date, without reusing either anchor. Of 1,507 eligible edges, 44 pairs survived. The 23 unmatched cues had 19 B returns, four A-only outcomes and six A-first wins. Some outcome windows can overlap. No model was trained. [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al. reannotates overlapping dates. [S04](../../SOURCES.md#s04-may-recordings) from Gubnitsky et al. includes 243 unassigned rows among 758. All are retained for screening. None of the six-second outcomes had an unassigned start.

## The two required contrasts

All paired columns below give cue, control. B present includes both. An A-first win requires a lead over B of more than 50 ms or no B. Neither means no assigned start.

| Panel or check | Pairs | B present | A alone | A first |
|---|---:|---:|---:|---:|
| S19A | 44 | 36, 36 | 4, 3 | 9, 22 |
| S01 | 47 | 39, 38 | 4, 3 | 9, 22 |
| S04 | 15 | 11, 10 | 3, 1 | 4, 3 |
| S19A by 12 s | 44 | 40, 39 | 2, 3 | 10, 23 |
| S19A later listing | 35 | 30, 30 | 3, 2 | 6, 19 |
| S19A same file | 30 | 23, 24 | 5, 2 | 10, 13 |
| S19A 10 ms guard | 39 | 33, 33 | 4, 1 | 9, 19 |
| S19A match prior entry | 33 | 26, 26 | 4, 2 | 7, 15 |
| S19A one recent other code | 26 | 21, 22 | 2, 2 | 4, 12 |

On S19A both roles appeared in 30 vs 27 windows, B alone in 6 vs 9 and neither in 4 vs 5. B returned in both arms of 32 pairs, only after the cue in four, only without it in four, and in neither arm in four. By equal dates the B reduction was +0.35 percentage points (leave-one-group range -9.62 to +5.38), the A-only increase +2.27 (-5.56 to +7.50). Both exact one-sided sign-flip tails were .50. Four and two of nine groups contributed nonzero differences. Neither contrast met the 10 point criterion. The two May dates gave B reductions of -9.09 points and zero. No displacement claim. The data cannot exclude a smaller effect or a change in unlisted calls.

| S19A date tag | Pairs | B present | A alone | A first |
|---|---:|---:|---:|---:|
| 061b | 26 | 23, 24 | 1, 1 | 4, 14 |
| 078a | 2 | 0, 0 | 2, 1 | 2, 1 |
| 085a | 4 | 3, 3 | 1, 0 | 1, 1 |
| 090a | 2 | 1, 1 | 0, 0 | 0, 1 |
| 091a | 2 | 2, 2 | 0, 0 | 0, 0 |
| 097a | 1 | 1, 1 | 0, 0 | 0, 1 |
| 100b | 2 | 2, 1 | 0, 1 | 1, 2 |
| 114b | 2 | 2, 1 | 0, 0 | 0, 0 |
| 115b | 1 | 1, 1 | 0, 0 | 0, 0 |
| 119a | 1 | 1, 1 | 0, 0 | 1, 1 |
| 134a | 1 | 0, 1 | 0, 0 | 0, 1 |

March 2 supplies 26/44 pairs. Treating no-B outcomes without a later listing as unknown puts the date-balanced B reduction between -9.09 and +7.17 points, holding all other outcomes fixed. That is a sensitivity range for file ends alone. A later mark cannot guarantee complete detection. The history comparison already differed before the second series, with analogous entries after the preceding series in 20 vs 4. Matching this flag gave 26 B returns in each arm of 33 pairs. The ordinary activity of the other role is a strong rival.

## First place and a lasting handoff differ

The following analyses were specified after seeing the initial contrasts. In the cue arm, B reappeared by 12 seconds in **three of four** A-only windows, versus zero of three controls. S19A lines 1800, 1382 and 517 illustrate the later returns, 1408 the exception. The first two dates share a wearer group. In all eligible windows before matching the corresponding counts were 5/8 and 22/48. On S04 the paired counts were 2/3 and 0/1, with no later coverage marker for the remaining cue. These small, selected comparisons do not establish a delay or active interruption. Even when A came first, B appeared by 12 seconds in 8/9 vs 19/22 S19A cases.

A came first less often with the early cue (9 vs 22). Exchange the two B times within each pair, keeping A times fixed, and it is 12 vs 21. Averaging over both assignments attributes 11 of the 13 fewer wins to A timing or absence and two to B. The corresponding equal-date decomposition is -22.12 and -4.11 points. Projecting B from its preceding onset interval alone gives 8 vs 22. Without March 2 the actual counts are 5 vs 8. With one recent other code per arm they are 4 vs 12. May has 4 vs 3 actual and 2 vs 2 projected. This accounting check explains why an ordering difference does not identify a response by B.

## Did both recorders agree?

For 133 S19A anchors already linked to another tag, the two views agreed on any later mark in the window, with 107 positive and 26 empty on both. The 107 first starts were linked in the published table. The role transition agreed in 102. Among the 24 windows with a change in either view, only 19 agreed on change. For example, anchor lines 3538 and 3632 lead to linked lines 3540 and 3634 with differing role transitions. These are selected shared starts. Linked annotations do not independently certify voices or completeness. See [#217](../../theories/failed/next-role-agreement.md) and [the paired-row list](../../tools/coda-pairs.md).

## Replay

Use Node.js 20, no packages. Place the unmodified files in DATA under roles.csv, dialogues.csv and coda-pairs.csv. Put the 27 S04 worksheets named at the top of the program under DATA/S04. Run from the repository root.

    node experiments/repeat-turn/repeat-turn.mjs DATA > scores.json

- [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
- [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
- [S04](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
- [coda-pairs.csv](https://github.com/DenisSergeevitch/whales2human/blob/f99913c1ab45910e030a67729fe1b7a70d3721a6/tools/coda-pairs.csv)

Versions, credits and reuse limits are in the [plan](../../experiments/repeat-turn/plan.md) and [source ledger](../../SOURCES.md). The script checks SHA-256 for all 30 files. Read log, six.daily, twelve, pairs, trace, post and check for each panel. The check totals in order are B present, A alone and A first, each cue then control. Expect S19A `[36,36,4,3,9,22]`, S01 `[39,38,4,3,9,22]`, S04 `[11,10,3,1,4,3]`. A separate CSV reader and reconstruction verify every matched locator, both horizons, crossed counts and delayed returns. The BIFF reader is shared. Truncation and insertion at the cutoff left all issued histories unchanged. Both versions ran in V8 with verified bytes supplied from memory. The shell invocation was not tested. No new independent confirmation, progress change, intent or biological silence is claimed. A decisive test needs independently localized callers, known listening coverage, earlier motion and continued recording after the final call.
