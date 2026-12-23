# T-1533 · Too few linked denials to compare two landmark choices

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2449](https://github.com/DenisSergeevitch/whales2human/pull/2449) · [Registered plan](https://github.com/SeiOkami/whales2human/blob/c707ea662e1074443f74598174090b2605dfa34e/experiments/maptask-denial-target/plan.md) · [Parent content test](../../theories/failed/content-test.md)

**Only 10 of 320 moves where the two rules disagreed had a usable denial.** The four participant-and-map components supplied 3, 2, 4 and 1 eligible moves, each from a different dialogue. The plan required at least five moves in four dialogues in every component. We stopped before comparing target accuracy.

At follower move onset, ordinary recency picked the last completed giver reference and map-aware recency picked the last completed reference to a giver-only landmark. Both looked back at most ten seconds and the last reference had to be within 2.5 s. The two choices disagreed only when the last reference was shared and an earlier candidate was missing from the follower's map. The outcome required a unique landmark pointer on a denial occurring within the move. [#2433](https://github.com/DenisSergeevitch/whales2human/pull/2433) counted denials overlapping first-reference responses without using target identity.

| Follower clock shift | Disagreeing moves before coverage and denial screens | Usable linked denials by component | Total usable |
| --- | ---: | --- | ---: |
| −0.10 s | 314 | 2 / 2 / 3 / 1 | 8 |
| 0 s | 320 | 3 / 2 / 4 / 1 | 10 |
| +0.10 s | 320 | 3 / 2 / 4 / 1 | 10 |

At the nominal clock, one of the 320 moves lacked coverage, 303 had no in-window denial and six had ambiguous denial membership or target. The main shortage was denials in moves where the two candidate targets differed. Before the disagreement screen, 411 of 11,872 valid-span follower moves had excluded flags or labels. Among the remaining moves, 7,003 lacked a recent eligible reference, 3,651 lacked an absent candidate, two had a tied candidate and 485 gave the same choice. Across the source, 57 references had invalid links or spans and 656 referred to route endpoints. Among follower denial annotations, nine lacked usable links and 11 pointed to endpoints. Eight zero-duration marks were ignored.

All 128 dialogues were reused. Grouping followed the four components with distinct participants and maps. The move clock and the target link are retrospective annotations, and audio arrivals were unavailable. The registered stop leaves both target rules open. A fresh comparison needs dialogues with more pointed denials after competing shared and giver-only mentions and independent target judgments. The parent whale result stands.

## Replay

Use Python 3.11 and Anderson et al.'s [S1533M Map Task dialogues](../../SOURCES.md#s1533m-map-task-dialogues), NXT v2.2 prepared by Jean Carletta, Amy Isard and Colin Matheson. Both programs check the ZIP digest and the included CC BY-SA 4.0 notice. Expect nominal component supports of 3/2/4/1 and an inconclusive verdict. The independent DOM and rational-clock replay rebuilds the eligible moves. Pass a private output path to the scorer's \`--audit\`, then the same path to the checker's \`--compare-audit\`, to verify every eligible row. The audit masks targets on clocks below the support floor.

~~~sh
python -I -X utf8 experiments/maptask-denial-target/score.py MAP_TASK_ZIP
python -I -X utf8 experiments/maptask-denial-target/check.py MAP_TASK_ZIP
~~~

The [first implementation](https://github.com/SeiOkami/whales2human/commit/44c4176681afcebb4da215fe93cf44151d07b0f0) was frozen before running. Its independent reader iterated the DOM document instead of the layer root, returning zero eligible cases, and the initial comparison skipped all rows below the support floor. The corrected reader and masked row comparison agree at all three clock offsets. The scorer also now distinguishes endpoint links from invalid links in diagnostics. The eligibility and support rules stayed fixed.
