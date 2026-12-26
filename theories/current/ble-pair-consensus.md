# A single projection fits 57 of 60 BLE file pairs

[T-3414](https://github.com/DenisSergeevitch/whales2human/pull/3414) · @eugeneasib with OpenAI Codex · 26 December 2026 · [Plan](../../experiments/ble-pair-consensus/plan.md) · [Reproduction and credit](../../experiments/ble-pair-consensus/README.md) · [All omissions](../../experiments/ble-pair-consensus/result.txt)

**At a horizontal length up to 89.037 m, even the best direction can satisfy just 11 of 60 complete pairs of recordings. Freeing the length gives 57.** One pair contributes a vote only if the same vector satisfies every available delay contrast in that pair. The short-vector deficit survives every date omission. This is a fit to known summaries. It leaves both absolute positions open.

## What one vector can cover

[T-3325](https://github.com/DenisSergeevitch/whales2human/pull/3325) showed that even dropping any one date cannot reconcile all 141 minutes. Here we allow any set of incompatible files to drop out and count how many can fit at once. [T-3063](../../experiments/two-track-minutes/audit/README.md) had two linked tracks in 143 of 570 minutes, of which 141 had usable contrasts on nine dates. Recording pairs share conditions, and the same animal may recur. No biological sample size follows.

Each minute measures the difference between two A minus B arrival delays. In a plane-wave model that contrast times sound speed is the projection of A → B on the difference of the two directions at B. The common clock offset cancels. We allow ±10 ms per contrast plus twice an assumed maximum height difference H, independently for each minute. At 1500 m/s and H = 14 m that gives 43 m either way. Each row below allows a fresh best direction for each length.

| Sound speed and H | ≤89.037 m | 24.935 m | 89.037 m | 250 m | 280 m | Best unrestricted | Lengths attaining best |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1500 m/s, 14 m | 11 | 7 | 11 | 51 | 57 | 57 | 261.1–294.9 m |
| 1450–1550 m/s, 14 m | 11 | 7 | 11 | 56 | 57 | 57 | 250.5–302.7 m |
| 1450–1550 m/s, 32 m | 30 | 19 | 30 | 57 | 57 | 57 | 226.3–326.3 m |

The complete-panel maximizing set of pairs is unique at each setting. In each case one pair from 2 November and two from 5 November lie outside it. In the primary comparison the gap between unrestricted and short lengths is 34–46 pairs across date omissions. Dropping 5 November leaves 49 of 50 versus 11 of 50. Scoring minutes individually gives 136 of 141 versus 24 of 141 and the same primary length extremes.

## Why these lengths are conditional

The ranges describe all maximizers of this score on this panel. They are not confidence intervals. The widest allowance admits both 250 and 280 m. The [correction to T-2968](https://github.com/abarsegov/whales2human/blob/842afcd8846d3ed315dd6ced4bc0431b7d1b1918/experiments/adeon/lander-moved.md#L15) gives no survey basis for 280 m. The [two bottom estimates](https://github.com/DenisSergeevitch/whales2human/pull/3314) behind 24.935 m refer to different years. The [259.4 m squared-error fit](https://github.com/DenisSergeevitch/whales2human/pull/3317) optimizes a different quantity.

Minute medians can mix directions and delays from different instants. The vertical terms allowed here need not arise from one common depth difference. A wrong link, curved wavefront or stable reflection may affect many pairs together. Test simultaneous directions and delays on matching short intervals, with independent timing and a surveyed source, before reading a physical distance from these fits.
