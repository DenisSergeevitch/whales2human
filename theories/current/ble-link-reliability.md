# Do repeatable links predict smaller errors in the BLE delay model?

[T-3416](https://github.com/DenisSergeevitch/whales2human/pull/3416) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory HEAR methods

**The planned screen failed.** Within comparable file pairs the weighted miss rate was 8.33% whether the minute passed the screen or failed it. Only 2 of 21 errors above the tolerance entered this comparison. The screen cannot be trusted to isolate the [geometry problem in T-3325](https://github.com/DenisSergeevitch/whales2human/pull/3325) on this evidence.

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/ab61f72be7d34ce58c573d48ec3a22a8e2b66eb2/experiments/ble-link-reliability/plan.md) · [Replay and sources](../../experiments/ble-link-reliability/README.md) · [All dates and omissions](../../experiments/ble-link-reliability/result.txt)

## Which comparisons were possible?

We reused the [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) minute summaries from Blake Escarpment. Of 570 overlapping minutes, 228 were candidates, 143 had a pair of timing links and 141 supplied a delay contrast. A minute passed if the original method had only one eligible choice of two links and both [T-3238](https://github.com/DenisSergeevitch/whales2human/pull/3238) regroupings found two links. The new groups can contain different clicks. We assigned this flag before comparing errors. The screen itself uses the same recordings, timing patterns and direction-dependent grouping. It supplies no independent source identity.

For each of nine dates, fit the horizontal vector on all other dates, with each training date weighted equally. At 1500 m/s, score a miss above 43 m of projected path difference, allowing 10 ms and twice a possible 14 m height difference as in [T-3317](https://github.com/DenisSergeevitch/whales2human/pull/3317). The equal-date mean absolute error reproduced 21.658 ms. The 21 misses here use dates excluded from fitting. T-3317's 10 misses at the all-date fit use those same dates in training.

| Comparison | Pass | Reject |
| --- | ---: | ---: |
| All minutes, misses / minutes | 10/46 | 11/95 |
| Only pairs with both classes, misses / minutes | 1/18 | 1/20 |
| Same pairs, weighted equally within each date, then dates equally | 8.33% | 8.33% |

Only 14 of 60 file pairs had both classes, on 30 October and 2, 5 and 6 November 2019. The 46 other pairs contributed to training and to the all-minute totals. They cannot tell us how the two classes compare in the same pair. The coverage minimum of five mixed pairs on three dates was met. **Zero of four dates** gave a positive difference, against a strict majority required. The average gap was zero against a target of ten percentage points. Removing each date from the entire analysis and refitting gave gaps from −4.17 to 0 percentage points. The secondary average absolute error favoured passes by 0.925 ms, ranging from −0.223 to +1.985 ms gain across deletions.

A check after scoring found **all 14 mixed pairs had equal miss rates in the two classes**. Most misses occurred in files we could not compare internally. At 18:46:27 UTC on 5 November, a passing minute missed by 711.968 ms. This is a [known timing exception](https://github.com/DenisSergeevitch/whales2human/pull/3298) on previously inspected sound. The other grouping flags cannot establish which arrival went with which.

## What changed under the other program?

Applying [@GusevV1987’s 12 label changes](https://github.com/DenisSergeevitch/whales2human/pull/3238#issuecomment-8088535749) changed just one combined screen decision among the 141. The same 14 pairs gave the same zero gap. Uniqueness alone, raw regrouping alone and regrouping the screened table alone gave +3.33, −3.33 and +10.00 percentage points on different matched subsets. Only one of five contributing dates favoured regrouping the screened table alone. The [T-3249 shortlist](https://github.com/DenisSergeevitch/whales2human/pull/3249) gave a zero gap and already uses angular and delay screens. These diagnostics cannot substitute for the primary test.

The remaining question is whether the errors persist when the direct arrivals are timed independently and the sources are at surveyed positions. A stable echo, incorrect pairing, errors in direction or a poor propagation model could each produce this result. No new encounter, whale count, recipient or behaviour follows.
