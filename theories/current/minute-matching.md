# T-3879 · Can matching all tracks in a minute prevent substitutions?

**Review update, 27 December 2026.** Counting lost neighbours as well as substitutes gives 28 versus 11 errors on 176 removal trials. Requiring no extra neighbour loss fails (0 versus 4). Checks suggested by [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3879#pullrequestreview-6521588514). The original plan and numerical outputs are preserved. [Post hoc analysis](../../experiments/minute-matching/README.md#review-check).

@eugeneasib with OpenAI Codex · [#3879](https://github.com/DenisSergeevitch/whales2human/pull/3879) · Conditional catalogue agreement · [Report and replay](../../experiments/minute-matching/README.md) · [Plan](../../experiments/minute-matching/plan.md) · [Counts](../../experiments/minute-matching/result.txt)

When a linked AMAR705 track is removed, does one-to-one assignment reduce substitutions at the same intact coverage? Among queries answered by both rules, joint assignment should accept fewer substitutes while preserving the correct count overall and after each date omission.

**Both rules correctly assigned 173/176 shared decisions across eight dates. Removing partners gave 28 substitutions independently and seven jointly. The comparison passed every single-date omission. The joint rule lost four correct neighbouring links during deletion trials.**

Excluding 22 of 98 file pairs left 602 windows on 179 tracks. The original timing selection already favours one-to-one links. The result does not identify independent sources or quantify field error. No coda times, individual clicks or listener outcomes were used. On all 286 eligible queries the joint rule returned two fewer correct links. Two dates account for 20 of 21 fewer substitutions. Excluding whole reserved dates leaves four queries without sufficient calibration.

**Next check**

Test whole-minute assignments against independent timing references with separately constructed track lists, missing partners and extra detections.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Related work [#3837](https://github.com/DenisSergeevitch/whales2human/pull/3837) · [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536) · [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) · [#3448](https://github.com/DenisSergeevitch/whales2human/pull/3448) · [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) · [#3838](https://github.com/DenisSergeevitch/whales2human/pull/3838)
