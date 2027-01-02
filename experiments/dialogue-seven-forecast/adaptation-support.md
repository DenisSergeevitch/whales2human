# Individual adaptation: is there enough repeated partner history?

**T-2937 follow-up VII, 25 December 2026. Verdict: insufficient support, no adaptation outcome scored.** [Frozen protocol](adaptation-support-plan.md) at 83bc64cf before recount. Same already-used Dominica encounters, not biological replication. Parent adaptation had 3 anchors on 2 dates. We ask whether better identity labels alone could rescue the conditional ten-second marked-return forecast, and whether local partner-role distinctions survive a second annotation export.

Closest work: [T-781](../../theories/failed/even-opening.md) retired the partner-specific interpretation after an even-reference control; [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) and [#422](https://github.com/DenisSergeevitch/whales2human/pull/422) compare sequential content/copying against shared context and own repetition. [T-2524](../../theories/current/second-voice.md) flags apparent multiple voices in role 2 of sw061b00. The present question is history support/identifiability rather than another copying prediction. No waveform or recipient arrival checked; role labels local to recording, not stable individual IDs.

## What counts

Original [plan](plan.md), extraction and result unchanged. Nonfocal anchor where earlier focal history exists, including final rows of clean runs in the prefix inventory; eligible earlier adjacent nonfocal→focal pair in same clean run (possibly prior run in same date/tag/REC/Bout group), gap ≤10 s, both before anchor. Prior-run focal end at least 0.05 s before anchor onset. Parent content requires immediate marked focal return ≤10 s. The condition “same and different partner history” requires at least two eligible earlier pairs. A label-agnostic ceiling counts every anchor with ≥2 prior pairs as if identity could always provide both relations: an optimistic upper bound that need not be simultaneously attainable. It does not relax timing or grouping, add new marked events or measure truly observed opportunities. Even prefix inventory uses retrospectively cleaned runs, not a coverage-defined risk set.

| Cohort | Anchors / dates | 0 / 1 / ≥2 prior pairs | Both local roles / dates | Optimistic ceiling / dates |
|---|---:|---:|---:|---:|
| Parent content, all | 105 / 12 | 40 / 27 / 38 | 8 / 2 | 38 / 7 |
| Parent content, omit sw061b00 | 83 / 12 | 33 / 22 / 28 | 3 / 2 | 28 / 7 |
| Parent content, omit largest original date | 62 / 11 | 26 / 16 / 20 | 1 / 1 | 20 / 6 |
| Prefix inventory, all | 397 / 14 | 137 / 129 / 131 | 29 / 4 | 131 / 11 |
| Prefix inventory, omit sw061b00 | 291 / 14 | 93 / 107 / 91 | 21 / 4 | 91 / 11 |
| Prefix inventory, omit largest original date | 229 / 13 | 79 / 91 / 59 | 8 / 3 | 59 / 10 |

Largest original content date is 2015-03-02 (43/105), also contains the 22 content anchors in sw061b00. Distinguish original unscored 3/2 from optimistic maximum of 28/7, even granting arbitrary perfect identities. This ceiling cannot meet predeclared coverage of ≥50 cases, ≥8 dates, ≥20 cases outside the largest; case and date minima fail separately even including sw061b00 (38/7). A minimum of 22 additional qualifying cases and at least one additional date beyond the optimistic restricted ceiling is necessary, not a sufficient power/sample estimate. Omitting the largest original content date leaves at most 20 on six dates; that just meets the weaker score-entry floor but not the acceptance floor. The broader prefix inventory (91/11 after exclusion) shows there are earlier-history anchors not retained as future marked focal returns; it cannot be used to replace missing outcomes or establish opportunities with no reply. No sample-size/power claim beyond necessary bounds.

## Local role partition across exports

Mutual links on exact tag, onset, click count and full ICI geometry; 3,521 at all .5, 1 and 2 ms thresholds. Require prior cross-export role credit, both earlier records linked, same REC as current S01 anchor, raw immediate focal successor at 0.05–10 s, both prior. Compare equality of caller labels *within* each export, not numbers across exports. Current target separately validated on original content parents.

| Set | Anchors with usable alternate links/role credit | Earlier pair instances | Joint earlier pair instances | Same/different flips |
|---|---:|---:|---:|---:|
| Prefix inventory | 369/397 | 542 | 504 (355 same, 149 different) | 0 |
| Parent content | 100/105 | 146 | 141 (113 same, 28 different) | 0 |

Counts of earlier pair instances include repeated reuse of one pair at different anchors; not independent observations. Remaining prefix instances 12 missing anchor link, 26 missing pair link; content 3 and 2 respectively. 359 prefix / 93 content anchors have strict earlier same-REC focal/nonfocal role credit. Of 105 content targets, 99 jointly scoreable (4 no anchor link, 1 role credit failed, 1 target link missing). Excluding sw061b00, 77 joint targets; exactly three (anchors 354, 398, 1820) have both same/different histories across exports and strict same-REC role credit. All original adaptation cases survive, but the original failure to reach a scoring sample remains. No relation disagreement under tested links; agreement among annotations of the same encounters cannot show an individual was assigned correctly or heard a partner's coda.

**Next study:** prospectively define risk windows on independently identified, continuously observed callers and focal recipients; seek repeated exchanges with at least two distinct partners within a focal whale's history and reserve independent dates/social units. Do not equate role 2 across deployments or missing marked returns with silence. Test held-out focal response type with context/own past coda baseline, paired role-preserving decoy control and a pre-score power calculation. The current audit shows why identity cleanup alone is insufficient for this exact parent endpoint; do not fit a model to three cases.

## Reproduce

Sources: Assayag, Gero, Paradise, Diamant and DSWP [S19A](../../SOURCES.md#s19a-retagged-deployment) pinned aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`; Sharma, Gero, Payne, Gruber, Rus, Torralba, Andreas and DSWP/CETI [S01](../../SOURCES.md#s01-dominica-dialogues) pinned 7228c8eed2cc27ddd23b74c51aeccec9d762389e, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`; parent result SHA-256 `3c21ea32b2cbbfa18e2d94b969161f7f5daad52e3ba01b702b56e48a2fc14065`. Source download and environment in [README](README.md) and [opener crosswalk](opener-crosswalk.md). Parent feature/extractor and CSV parsers unchanged. Independent SQL reconstruction of prior pairs from parent clean runs, mutual links, chronological successors, 1,191 anchor checks, 1,626 history-instance checks and all eight support tables; exact original pair digests and three jointly eligible IDs. Shared parser and clean-run rules are not independent validation. Byte-identical repeat.

- Result SHA-256 `4765969ed8ff4ccd141d78f00c06bc24b04e25b3d26e90914fd8643b3f06a84e`
- Checker SHA-256 `cb75011cb3deecdb156bb375a94eedb6a5b06af7fd456510ba483db550d5a4eb`

No external contact, new dataset, raw source redistribution or biological discovery.
