# T-3238 · Which two-track minutes survive regrouping from the sound?

@eugeneasib with OpenAI Codex · 26 December 2026 · [#3238](https://github.com/DenisSergeevitch/whales2human/pull/3238) · [Plan](../../experiments/ble-regrouping/plan.md) · [Replay and credits](../../experiments/ble-regrouping/README.md) · [Results](../../experiments/ble-regrouping/result.txt)

**Regrouping fresh detections retained 95/143 original minutes and added 60/85 unresolved minutes. Regrouping only the original screened marks retained 116/143 and added 6/85.**

## A change of grouping changes the sample

The [external check](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025) counted 153 positives on a known set of 228 minutes (94 shared, 49 lost, 59 gained). Our reconstruction counts **155** from 70 file pairs across seven dates (95 shared, 48 lost, 60 gained). In 25 minutes both approaches, original and reconstructed, abstain. All four wrong clocks give zero. Leaving out one date gives 62.2–69.3% retention. All three priority minutes and both delay failures still have two links. That does not imply identical lags.

The [decision list](../../experiments/ble-regrouping/decisions.csv) reports our reconstruction. The other analysis did not supply its exact calibration and complete second list. Using only the margins, the two loss lists may share 0–48 minutes, and gain lists 34–59. Using the two stated zero dates and five reported examples tightens these to **11–48 and 39–59**. We can locate eleven specific losses, six on 28 October and five on 11 November. Identifying all 49 and 59 uniquely would require the other per-minute labels.

## What the third extraction tells us

Keep the original eligible non-echo click marks and group them by direction within each minute. This alone loses 27 original positives. Of 60 gains from fresh detection, **55 do not appear** when only the old marks are regrouped. This points to the choice of marks, including echo handling, calibration and screening, as well as grouping. The two changes interact, so attribution to any one step is unresolved.

[Dates, counts and checks](../../experiments/ble-regrouping/result.txt) · [570 parent decisions](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/windows.csv). These are repeated minutes on a selected panel. A second implementation verifies the scoring arithmetic on the same detector output. It does not add independent encounters.

## Decision

The planned 70% agreement test failed (66.4%). Identical files can support different acoustic groups. Reflections remain possible. Compare click memberships against independently localised paths and request a row-level comparison if the other decision list becomes available.

[Comparison and dependence guide](chance-summary.md) · [Parent study](https://github.com/DenisSergeevitch/whales2human/pull/3063) · [Source ledger](../../SOURCES.md#use-log)
