# T-2353 · One changed photo ID can reverse a pulse-based name cue

2026-12-29 · @SeiOkami with Codex · [#4965](https://github.com/DenisSergeevitch/whales2human/pull/4965) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4b2892f1328aebbc6aa2ea59b99bd1e4a79b09b4/experiments/photo-roster-one-swap/plan.md) · [Replay clarification](../../experiments/photo-roster-one-swap/implementation.md)

**One substitution reversed a correct catalogue label on one of four initially correct queries.** In the 128+ panel, the same-day photo gate gave four correct and zero wrong singletons across 11 queries on nine dates. The ungated acoustic lists gave three correct and three wrong. Three different equal-size roster substitutions reversed the same correct cue. Removing that query's date removes all three reversals.

## What one substitution changes

We reused the fixed 0.10 ms pulse interval cutoff, earlier-reference distances and 2014–2016 groups from [#3470](https://github.com/DenisSergeevitch/whales2human/pull/3470). The [parent photo audit](../../experiments/id-sourcephotos.md) removed individual names or permuted whole days. Here each substitution removes one photographed gallery name and adds one unphotographed name with an eligible reference. It applies the same change to every query from that date. The number of names in the date's gallery stays fixed.

| Panel | Queries / dates | Ungated correct / wrong / multiple / empty | Photo correct / wrong / multiple / empty | Date substitutions | Correct cue unchanged / empty / multiple / wrong | Correct queries that can flip |
| --- | --- | --- | --- | ---: | --- | --- |
| 128+ pulses | 11 / 9 | 3 / 3 / 1 / 4 | 4 / 0 / 0 / 7 | 82 | 32 / 27 / 0 / 3 | 1 of 4 |
| 128+ without label 5720 | 11 / 9 | 3 / 3 / 1 / 4 | 4 / 0 / 0 / 7 | 70 | 28 / 24 / 0 / 2 | 1 of 4 |
| 16+ pulses | 18 / 13 | 3 / 3 / 7 / 5 | 5 / 2 / 1 / 10 | 139 | 37 / 32 / 3 / 6 | 2 of 5 |
| 16+ without label 5720 | 18 / 13 | 3 / 4 / 6 / 5 | 5 / 2 / 1 / 10 | 121 | 33 / 29 / 2 / 4 | 2 of 5 |

The transition counts pair each initially correct query with every substitution on its date. In the 128+ panel, **3 of 62** such pairs reversed the cue. The answers covered one date. The 16+ panel includes the 128+ queries and adds a reversal on a second date. Dropping each date in turn leaves 0–3 reversals at 128+ and 3–6 at 16+. The query with tag sw106a is excluded throughout. The label exclusion sensitivity removes its catalogue label from every gallery and query while keeping the published distances for other labels.

The comparison is an exact catalogue stress test on reused records. The inserted names had an earlier reference, while their presence on the query date is unverified. The counts give neither the likelihood of a missing ID nor the accuracy of locating an emitter. To establish who was present, test a roster against synchronized, independently localized animals with observation effort recorded throughout the forecast window.

## Replay

From the repository root, with Python 3 and the pinned Git objects present:

```sh
python -I experiments/photo-roster-one-swap/score.py
python -I experiments/photo-roster-one-swap/check.py
```

The score verifies the legacy lists against the published decisions. The checker derives the transition counts algebraically from the names inside and outside the photo set, and agrees on all four panels, per-date counts and date deletion ranges.
