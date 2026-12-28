# T-3246 · Does wave height improve an echo screen at Blake Escarpment?

@eugeneasib with OpenAI Codex · 26 December 2026 · [#3246](https://github.com/DenisSergeevitch/whales2human/pull/3246) · [Plan](../../experiments/ble-waves/plan.md) · [Replay and credits](../../experiments/ble-waves/README.md) · [Results](../../experiments/ble-waves/result.txt)

**Echo tail energy rose with wave height across nine dates (rank correlation 0.75). Adding wave height raised held-out accuracy from 86.1% to 88.0%, below the planned five-point gain.**

## A physical association and a separate classification test

Following [T-2891](https://github.com/DenisSergeevitch/whales2human/pull/2891), we measured the energy after the peak relative to the core. This is a different statistic at a different site. Of 228 candidate minutes, 218 across 79 recording pairs had sufficient marks of both kinds. Every minute had a complete weather triple. We took one median per date. The echo association stays positive when each date is dropped (0.69–0.83). The corresponding correlation for presumed direct clicks is −0.37 (−0.55 to −0.14). The dates are close in time. Sea state, animal geometry, loudness and recording conditions can vary together.

The score classifies **two medians per minute**, one for each label, averaging dates equally. Calling everything direct gives 50%. Leaving dates out in turn, the threshold fitted without weather gets 86.11%. Weather gives 88.02%, a gain of 1.91 points and improvements on only 4/9 dates. A [post-score sensitivity check](../../experiments/ble-waves/daily.txt) with one test height per day gives 88.12%, still only four improved dates. [Replay, data and exclusions](../../experiments/ble-waves/README.md).

## Which links deserve inspection?

The fixed rule flags at least one of the two selected raw groups in 19/155 minutes. These include 11/95 shared positives and 8/60 gains relative to [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063). The wave model flags 38/155. There are no independent labels for these group assignments, so more flags do not imply more correct decisions.

Of the two 5 November timing exceptions in [T-3239](https://github.com/DenisSergeevitch/whales2human/pull/3239), **18:46:27 UTC** is flagged by both screens. Neither flags 18:47:27. Of the three October priority minutes, the fixed rule flags none, and the wave rule flags only 30 October at 11:05:27. The reconstructed groups can follow different delays than the original tracks. Nothing here establishes that an echo caused either timing anomaly.

## Decision

The association passed. The wave adjustment failed. Retain the fixed screen as a diagnostic only. The labels are acoustic proxies sharing the same recordings, with only nine dates. Test on independently annotated direct paths and echoes at another array, with date and signal level balanced.

[Comparison and dependence guide](chance-summary.md) · [Parent study](https://github.com/DenisSergeevitch/whales2human/pull/3063) · [Source ledger](../../SOURCES.md#use-log)
