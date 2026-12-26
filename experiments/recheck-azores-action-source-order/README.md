# Four named movement starts and one surviving acoustic lead

T-113 follow-up · [#3196](https://github.com/DenisSergeevitch/whales2human/pull/3196) · @SeiOkami with OpenAI Codex · 26 December 2026 · One reused encounter

Two of four visually marked movement starts follow an annotated coda or rapid train start within ten seconds. **One of four** follows a block completion that excludes the moving whale under the published role label and remains earlier with 1.25 s of modeled time uncertainty. The mirrored comparison gives three of four on nominal starts and one of four under the stricter completion rule. One case survives the annotation checks. The release supplies no measured bound relating a direct sound at a whale to its true movement onset.

## What changes under the stricter reading?

| Visual source row | Marked action | Nominal acoustic leads | Why it did or did not survive |
| --- | --- | --- | --- |
| 8 | W3 shallow dive | Coda, acoustic row 9 | The off-tag role excludes W3 under the published labels. Block completion is 3 s earlier. It remains in the ten-second lead window throughout the primary timing scenario. |
| 9 | W1 shallow dive | None | No eligible starting mark in the lead window. The mirrored window contains one coda onset whose sender could be W1. |
| 10 | W2 shallow dive | Codas, rows 12 and 14 | Row 12's nonfocal role admits W2 as the emitter despite a 6 s lead at completion. Row 14 is tagged focal, so excludes W2 under that label, but completion has just a 1 s lead. The timing scenario includes a coincident or later completion. |
| 16 | W1 directed turn | None | The rapid train, row 47, starts 5 s after the turn. Its nonfocal role also admits W1 as the emitter. |

Of 32 visual annotation rows, three describe the shallow dives and one the directed turn. The other 28 do not give a new named movement start under the plan. They include an already approaching whale entering view, an approach described in progress, a surfacing and join with no separate onset of horizontal movement, and rolls, gape, contacts or ongoing swimming. A reversed no-video interval on row 12 is abstained from. The table supplies no continuous, action-independent risk windows. Of 59 acoustic rows, 39 coda blocks and one marked rapid train qualify, all with a marked end. Two coda annotations share a start. Both remain in the audit and each action counts at most once. A code abbreviated to C falls outside the explicit CODA(S) rule.

| Rule, common four actions | Lead | Mirrored lag |
| --- | ---: | ---: |
| Nominal start, any role | 2/4 | 3/4 |
| Nominal start, role rules out self | 2/4 | 1/4 |
| Nominal completion, role rules out self | 2/4 | 1/4 |
| Completion, role rules out self and timing scenario permits order | 2/4 | 1/4 |
| Completion, role rules out self and order holds throughout scenario | **1/4** | **1/4** |

All nominal starting hits admit a non-self speaker. The nonfocal row near W2 also admits self, illustrating why a possible second whale can overcredit one cue even when the action-level nominal count is unchanged. The focal row near W2 illustrates the separate dependence on completion and clock resolution. A 1 s symmetric perturbation can already erase the strict lead for this latter row. Under the nominal ±1.25 s timing band, removing W1 gives 2/2 nominal vs 1/2 strict; removing W2 gives 1/3 vs 1/3; removing W3 gives 1/3 vs 0/3. One encounter supplies no date-level uncertainty interval.

Shift every acoustic mark together. With the ±1.25 s band, there are 0 to 2 role-distinct guaranteed leads across shared offsets −5 to +5 s. Keeping the acoustic clock nominal gives one under each of the three uncertainty bands. At a +2 s shared shift, the primary strict lead drops to zero while the mirrored strict lag remains one. The complete sensitivity tables and per-case margins are reproducible. These shifts are scenarios. The sources do not supply a verified offset, registration precision, true movement onset, direct-arrival path or listener position. Playback, verified ear-level arrival and matched no-call opportunities were outside this audit. Continued group preparation is a competing explanation for the dive sequence described by the visual source.

The surviving W3 event is the shallow dive already used in [#1611](https://github.com/DenisSergeevitch/whales2human/pull/1611), where elapsed travel forecast it before the off-tag coda alarm. This audit compares attribution/readiness across all marked movements, so it leaves that behavioral result and [#113](https://github.com/DenisSergeevitch/whales2human/pull/113)'s first-contact comparison intact. The single surviving annotation pairing rules out complete loss under the stated assumptions. It remains one reanalysis of the same group. Seek calibrated continuous records of both whales, pre-cue movement and local baseline windows plus independent caller localization.

## Reproduce from the pinned annotations

Use the two original S117A v1 CSVs named in the [plan](plan.md), staged together under a private CASE1_DIR. Both programs verify raw SHA-256 and use only the Python 3.11+ standard library. Credit Alec Burslem, Marga Cerdà, Txema Brotons, Luke Rendell, Mónica A. Silva and Rui Prieto for the acoustic and visual annotation. Source permission for redistribution was not documented. The repository carries original code, case dispositions and locators only. [S117A source and reuse](../../SOURCES.md#s117a-azores-audit).

```sh
python -I -X utf8 experiments/recheck-azores-action-source-order/score.py CASE1_DIR
python -I -X utf8 experiments/recheck-azores-action-source-order/check.py CASE1_DIR
```

Expect 32 visual rows, 59 acoustic rows, four action rows, 40 accepted acoustic blocks and 2/4 vs 1/4 lead matches, with the mirrored outcome of 3/4 vs 1/4. Add `--details CASES.json` to the first command to create a complete case and exclusion ledger privately. Save the first command's stdout as UTF-8 `SCORES.json` and pass `--compare SCORES.json CASES.json` to the second command to check all 33 uncertainty scenarios and the nominal/primary case ledgers. Unprinted score cells are zero. The manual visual coding had a separate movement-vocabulary review before any acoustic row was read. The second implementation re-identifies action rows from the original descriptions and checks the interval scorer by enumerating all compatible quarter-second shifts. These are checks on the tables by the same agent using separate procedures. Inspect the original visual notes, especially rows 5, 15, 17, 27 and 30, to confirm the manual exclusions. The plan did not change after inspection.
