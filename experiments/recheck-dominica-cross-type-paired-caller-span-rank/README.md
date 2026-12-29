# Cross-type duration order has two comparable date pairs

[T-806](../../theories/current/coda-806.md) follow-up · @SeiOkami with Codex · 26 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/a94e2b570b0db1c83794b8e62d7aa17a69310fe1/experiments/recheck-dominica-cross-type-paired-caller-span-rank/plan.md)

**Erratum (2026-12-28).** The S01 revision in the frozen plan contains an extra `c`. Retrieve [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) at revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`. Its SHA-256 matches the plan's pin, `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. [Review correction](https://github.com/DenisSergeevitch/whales2human/pull/3969#pullrequestreview-6522234723).

Only **two date pairs** support the planned test of whether two caller codes keep their relative duration order across five-click types. Both comparisons come from one pair of caller codes in one unit on three dates, using 54 marked codas. The minimum was eight dates, three caller-code pairs and two units. The cross-type estimate remains unscored. Requiring originally equal call counts also leaves zero cross-type comparisons.

## Where coverage is lost

Of 4,930 historical keys in each release, 1,610 belong to the 21 spent dates. All 1,610 passed the key, date, unit, code, click count and interval checks. Four exactly repeated vectors were removed. Of the 1,606 remaining calls, 307 lacked an eligible unit or code; 87 of the 1,299 named calls had an unknown or excluded type. Eleven excerpt cells held only one named caller.

| Screen | Caller-code pair × dates |
| --- | ---: |
| Both marked on same date and unit | 68 |
| Share an excerpt | 56 |
| At least two calls for each in a shared excerpt | 54 |
| At least two five-click calls for each in a shared excerpt | 40 |
| At least two calls of one exact five-click type for each in a shared excerpt | 27 |

Seven caller-code pairs had these final panels on at least two dates. There were 26 within-caller-pair date comparisons with at least one common exact five-click type and two with a type change. The two date-pair comparisons with changed type also allowed a same-type comparison, but the planned matched score needed the primary coverage gate. The cross-excerpt near-repeat screen removed two more calls and changed none of these opportunity counts.

## Same-type calibration

For the same exact type within a shared excerpt, duration order agreed in **14 of 26** date-pair comparisons, with 12 reversals and no ties. The registered weighting gave **56.30% versus 50%**, with 2,816 of 8,192 whole-date swaps at or above the observed score (one-sided tail 0.34375). These comparisons used 374 codas, 13 dates, seven caller-code pairs and three units. Leaving out one date gave 45.19% to 78.52%. Leaving out one unit gave 44.44% to 67.78%. Allowing all lengths from two to ten clicks produced the same 26 comparisons. The larger screening range yielded no additional repeated same-type comparisons.

**Exploratory whole-date check (2026-12-28).** After seeing the planned scores, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3969#issuecomment-8122406306) pooled calls over whole dates using S01 alone, omitting S82R and the shared-excerpt requirement. Across types, ranks agreed once and reversed three times in four date pairs spanning five dates, three caller-code pairs and two units. For the same type, ranks agreed 14 times and reversed 19 times in 33 date pairs spanning 14 dates, nine caller-code pairs and three units. With the same weighting, same-type agreement fell from 56.30% on shared excerpts to 35.93% on whole dates, crossing the 50% reference. Pooling can mix recordings, so the lower score documents sensitivity to the grouping. The planned cross-type test requires shared excerpts and remains unscored.

[T-806](../../theories/current/coda-806.md) forecast call characteristics from an already supplied code. [#2455](https://github.com/DenisSergeevitch/whales2human/pull/2455) compared relative gap shape when both dates shared one type in an overlapping historical release. Its span comparator scored 55.56%. The calibration here compares duration order with a shared excerpt required at both dates and uses the original crossing and coverage rules. It cannot establish a caller-specific tendency across types. The labels are retrospective, dates can share animals and both tables describe the same calls. The next test requires repeated, comparably covered encounters with both callers independently located and two shared types.

## Replay

Use the original [S01 DominicaCodas.csv](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al., Project CETI and DSWP and [S82R Results.xlsx](../../SOURCES.md#s82r-recording-identifiers) by Diamant et al., Project CETI and DSWP. The [plan](plan.md) pins both digests. Use the corrected S01 revision in the erratum above. Separate table terms have not been established. Keep both tables and any case lists outside the repository.

From the repository root use Python 3.11 or newer. The scorer uses openpyxl 3.1.5. The checker uses only the Python standard library.

```sh
python -I -X utf8 experiments/recheck-dominica-cross-type-paired-caller-span-rank/score.py path/to/DominicaCodas.csv path/to/Results.xlsx
python -I -X utf8 experiments/recheck-dominica-cross-type-paired-caller-span-rank/check.py path/to/DominicaCodas.csv path/to/Results.xlsx
```

Both replays give identical aggregate JSON, including the eligibility counts, primary `null`, calibration `76/135` and date-swap count `[2816, 8192]`. Codex independently re-parsed workbook XML, reselected the excerpt panels and recounted the complete votes and omission scores. Add `--cases path/to/private-cases.json` for refusals, candidate panels, votes and exclusions. The plan was committed before coordinator-authorized local scoring, which preceded public draft publication. No discovery changed.
