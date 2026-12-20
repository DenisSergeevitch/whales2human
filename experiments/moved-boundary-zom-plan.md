# T03 · Independent moved-boundary replay

**Owner:** @zom-2018 · **Status:** exploratory sensitivity analysis, not replication.

**Result PR:** [#167](https://github.com/DenisSergeevitch/whales2human/pull/167).

This implements the frozen plan in [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107), plan commit `c1fa1c3473e35a43bd2cc1889d13bad1f7daa633`, independently of that branch's code (none was present when this plan was written). The same S01 development encounters and the single S05 birth encounter are reused. At freezing, no moved-boundary outcome had been inspected; scoring followed in PR #167.

## Frozen test

- Reuse W01 eligibility, duplicate filtering, the first 100 ms gap from click nine, the two-click allowance and up to three same-date peers. With no joining, reproduce Dominica **71/74**, **52/54 vs 32.67**, and birth **79/84**, **72/76 vs 42.17** before continuing.
- Join the next call by the same local voice when it starts less than **600 ms** after the current last click; repeat until no join qualifies. Calls overlapping the current last click also join. Apply the same rule to forecast calls and peers, and only to clicks after the forecast/click number.
- S01 voice/joining key = `(source, tag, Whale)`; S01 labels are local and retrospective. S01 TsTo uses the tag's timeline, so joining may cross RECs.
- S05 joining key = `(source, Recording, SegmentWhale)`. `SegmentWhale` is an **overlap index**, not proof of a caller or individual; same-index joining is a sensitivity rule. Any-voice joining tests that assumption, and a recurring number does not establish continuity of caller. S05 joining stays within one recording.
- Primary score = observed hits minus peer expectation. Launch values are **19.33** (Dominica) and **29.83** (birth). Fail if either falls to half or less; survive only if both retain at least 80% and the any-voice version retains more than half in both; otherwise qualified.
- Challenge with any-voice joining, a no-boundary 1 s window, a 0.1–5 s threshold sweep, missing later marks, short-call ceilings, and planted cuts at the first 100 ms gap. Delete each Dominica date and each S05 recording in turn. Report every hit-to-miss change and use a second implementation for all counts.

## Limits

This tests early annotation cuts only. It cannot recover clicks nobody marked, establish silence, identify a listener, or prove a biological ending. Blind audio annotation on new encounters remains necessary. Source CSVs stay outside the checkout and their pinned hashes are checked.

## Post-freeze implementation notes

Scoring was run after this plan was frozen. Review corrected the S01 voice key to the frozen tag+role rule (REC-local sensitivity gave identical scores), replaced the one-second window epsilon with shared click-time arithmetic, and added literal trigger-cut and post-forecast controls. Literal trigger-gap cuts abstain in **74/74** Dominica and **84/84** birth forecasts, so the plan-compliant verdict is **`no verdict`**. The separate post-forecast control recovers **66/66** and **69/69**, but does not validate trigger-gap detection. The score rule alone says `survives` (94.8% and 80.4% retention). Eligibility, peer matching, the 600 ms primary threshold and the verdict cutoffs were not changed; these notes do not select a new threshold from the results. Invalid planted validation takes precedence over score failure in the final verdict. Coverage uses a later mark after the forecast click; the plan does not explicitly specify the alternative after-last-click reading, so the two are not silently equated. The independent checker reproduces the full report without importing either project module. The birth label terminology was clarified after review: `SegmentWhale` is an overlap index, and any-voice results do not establish caller continuity; scores were not changed.
