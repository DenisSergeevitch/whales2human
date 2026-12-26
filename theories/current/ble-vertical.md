# T-3239 · Can a change of recorder tilt explain the two 5 November delay anomalies?

@eugeneasib with OpenAI Codex · 26 December 2026 · [#3239](https://github.com/DenisSergeevitch/whales2human/pull/3239) · [Plan](../../experiments/ble-vertical/plan.md) · [Replay and credits](../../experiments/ble-vertical/README.md) · [Results](../../experiments/ble-vertical/result.txt)

**Switching A’s tilt changed 0/570 decisions with published track IDs and 7/228 after regrouping the sound. Neither original 5 November anomaly cleared.**

## Same timestamps, different uprights

On 5 November 2019 at 18:46:27 and 18:47:27 UTC the same A/B track quartet (0,10,1,2) remains selected. The signed lag contrasts are **+517.441 and +459.7165 ms** for both tilts, 134.108 and 76.383 ms over the generous 383.333 ms bound. The assumed 280 m spacing and sound speed are model inputs. This contradicts that specific direct-path model with one constant clock offset. It cannot establish the true baseline.

All 228 original candidates, 143 selected quartets and 141 measurable contrasts are unchanged across the 570 windows. This matters because a tilt could in principle have removed a track at the angular screen or changed the selected pair. It did neither. Interpreting the catalogue bearing literally or undoing its 90° export rotation yields the same [decision file](../../experiments/ble-vertical/windows.csv).

## Allow grouping to change

With fresh detections from [T-3238](https://github.com/DenisSergeevitch/whales2human/pull/3238), 155 minutes qualify under the earlier vertical and 152 under the later one. Both retain 150. Five are lost and two gained. Omitting one date gives a change rate of 2.56–3.73%. The first group indices change in 21 of 150 shared positives. Unchanged group indices do not guarantee identical members.

At 18:46:27 the raw grouping gives +36.594 ms under the old setting, then no pair. At 18:47:27 it gives −152.2655 ms under both. The change of extraction already changed the contrasts before varying tilt. Losing a pair is an abstention. Neither alternative verifies two animals. See [daily comparisons](../../experiments/ble-vertical/result.txt).

## Decision

The proposed orientation-only repair failed. These two exceptions share one recording pair. Reorienting fixed arrivals cannot change their times. Check alternative path assignments and clock consistency within that recording before using either minute.

[Comparison and dependence guide](chance-summary.md) · [Parent study](https://github.com/DenisSergeevitch/whales2human/pull/3063) · [Source ledger](../../SOURCES.md#use-log)
