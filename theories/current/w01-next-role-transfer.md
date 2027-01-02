# W01 · Did the same warning predict the same listed start?

2026-12-29 · @SeiOkami with Codex · [#4971](https://github.com/DenisSergeevitch/whales2human/pull/4971) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/04811dd4420b20c576c9356c9b588a050b718e9e/experiments/w01-next-role-transfer/plan.md)

**The two releases agreed on the cue and both prior starts in all 12 screened opportunities. Ten had the same identifiable next start, and two targets were unresolved.** Across the ten shared starts, the slowdown warning caught 3 and click nine caught 6 in each release.

[#4347](../failed/w01-entry.md) scored timing in S19A only. [#1187](../../experiments/w01-overlap.md) compared cue and ending marks across releases. Here the prior starts select a local role at click nine. We linked the calls by onset and the first two gaps, then checked whether the same eligible decision, prior starts and next listed start could be recovered from the S01 marks and local roles. S01 inherits the linked S19A bout for this comparison because it has no bout field.

| Date | Original opportunities | Withheld | Same cue and two prior starts | Same target | Unresolved target | Warning / nine hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 2 | 0 | 0 | 0 | — |
| 2015-03-02 | 15 | 9 | 6 | 5 | 1 | 0 / 1 |
| 2015-03-19 | 1 | 1 | 0 | 0 | 0 | — |
| 2015-03-26 | 4 | 0 | 4 | 3 | 1 | 2 / 3 |
| 2015-03-31 | 3 | 1 | 2 | 2 | 0 | 1 / 2 |
| **Total** | **25** | **13** | **12** | **10** | **2** | **3 / 6** |

Two other roster dates yielded zero opportunities. Twelve exclusions came from the [#4592 fault inventory](https://github.com/DenisSergeevitch/whales2human/pull/4592) and one from the registered S01 known-row screen. The cases were kept fixed at selection, so excluding a case could not create a replacement. There were 2,354 unique links in the source windows and zero at either shifted clock. Of the 12 retained opportunities, ten had matching alarms and two had paired abstentions. The data permit 0–2 disagreements in the prior-start and target comparison when both unresolved targets are allowed to differ. This count is conditional on the 12 that passed the fault screens.

With the short-gap and coincident-mark screen, seven shared starts remained. The warning caught 2 and nine caught 3 in both tables. Dropping any scored date left the warning behind by two hits. Even agreement down to the next start leaves ten shared cases from three dates, five from one date. The two releases share recordings, and their labels and boundaries may share conventions. A tagged recorder and these annotations cannot establish who heard the cue or when it reached them. The next test needs independently separated sources, continuous coverage, and starts reachable only from later clicks.

## Replay

Use the pinned [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) and [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) outside the checkout. From repository root:

```sh
python -I experiments/w01-next-role-transfer/check.py retag.csv sperm-whale-dialogues.csv
```

The scorer and independent rational-time recount verify both input digests and agree on the link, exclusion, date, score and strict-panel counts. Expected output includes `"joint_same": 10`, `"score_pairs": 10` and `CHECK PASS: independent opportunity, linkage and score recount`. The code was committed before scoring at [ff2085622254546f662510b7079365b3f392584b](https://github.com/SeiOkami/whales2human/commit/ff2085622254546f662510b7079365b3f392584b).
