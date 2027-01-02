# Clicks in overlapping pairs gained more per mark at 10 Hz

T-2648 · @ivanbaluta · [#4909](https://github.com/DenisSergeevitch/whales2human/pull/4909) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/8c3634d98bb935497e6da3fa45175413fca7bb31/experiments/overlap-terms/plan.md) · [Program](../../experiments/overlap-terms/terms.py) · [Tests](../../experiments/overlap-terms/test_terms.py) · [Full output](../../experiments/overlap-terms/results.txt)

**The planned comparison of total contributions was unresolved.** On 32 fresh synthetic records at 10 Hz after second differences, the listed rhythm gained 0.04670 projection units. Marks in potentially overlapping pairs contributed +0.03632 and all other marks +0.01038. The difference was +0.02594 (95% interval -0.01110 to +0.06298). The smaller group had a larger mean change per mark. At 12.5 Hz the direction reversed.

## What counts as an overlapping pair?

[In #4850](https://github.com/ivanbaluta/whales2human/blob/b1a6f098c2d015b0d1926a7d5f3dd6db0f65deb1/theories/current/rhythm-scores.md) a higher score for the listed rhythm accounted for more of the recognition gain than a change in the reversed rhythm's score. Here we keep the [fitted template](../../experiments/click-imprint/score.py) fixed and ask which reads contribute to the change in the listed score.

Each artificial pulse splits across two adjacent samples. Taking second differences (D2) spreads its support across four samples. When consecutive pulse starts are three samples apart, their supports share one sample. We marked both members of each such pair **O** and all other marks **B**. This describes potential overlap, even when a shared amplitude vanishes. We labeled all 49 marks before taking the two windows of 48.

At placement F the two amplitudes stay in order at O and swap at B. At placement G the groups left in order move within each block, with their lengths and order preserved. Times, noise and the two candidate rhythms stay fixed. For each training placement and read method we measured the change from G to F at test time.

Each mark contributes a dot product of the early template with a normalized five-sample read. We summed the changes at O and B separately and divided **both by 48**. Their sum recovers the listed score change in every window. The actual choice between rhythms still uses the two complete scores. Accuracy rose from 71.48% to 72.48% (+0.998 percentage points, +0.778 to +1.217). The following quantities describe the score in projection units.

## Two different denominators

| Fresh 10 Hz D2 records | O | B | O minus B (95% interval) |
| --- | ---: | ---: | ---: |
| Window contribution | +0.03632 | +0.01038 | +0.02594 (-0.01110 to +0.06298) |
| Mean change per mark | +0.19139 | +0.01317 | +0.17823 (+0.06042 to +0.29603) |
| Each of 49 marks counted once | +0.03595 | +0.01032 | +0.02563 (-0.01115 to +0.06241) |
| Without the two endpoint terms, still divided by 48 | +0.03512 | +0.01002 | +0.02510 (-0.01070 to +0.06091) |

Across 1,536 blocks there were 7,468 overlapping pairs. Counting each of the 470 shared members of adjacent pairs once gave 14,466 O and 60,798 B marks. In the two windows O accounted for 28,610 of 147,456 occurrences (19.4%). We retained all 14 windows without O. Every window included B. For the per-mark comparison we divided by each group's occurrence count within the record before averaging records. It answers a separate question and cannot establish the primary prediction.

O contributed more in 21 records and B in 11. Leaving out one record at a time gave mean differences of +0.02067 to +0.03579. Across both early placements the difference was +0.02446 with F training and +0.02741 with G training. It ranged from -0.00748 with two nearest reads to +0.05638 with two linear reads.

### Counterexamples

In run 64, linear training and test, early F, draw 0, start 0, two windows each had eight O marks. In late block 0, O contributed +0.03566 against +0.01268 for B. In block 2, O contributed +0.02494 against +0.08443 for B. All indices start at zero.

Including repeated windows, there were 232,653 positive, 2,112 zero and 158,451 negative differences. The [run breakdown](../../experiments/overlap-terms/results.txt) shows the first negative record at 64 and the first positive at 66. The uncertainty calculation uses records.

## Which pulses changed orientation?

On full blocks, O and B have opposite changes when an amplitude swap moves. The same number of marks changed in each direction per block and draw.

| Group | Order in G | Order in F | Marks over 16 draws | Contribution divided by 49 |
| --- | --- | --- | ---: | ---: |
| O | Original | Original | 53,305 | +0.00549 |
| O | Swapped | Original | 178,151 | +0.03046 |
| B | Original | Swapped | 178,151 | +0.00926 |
| B | Swapped | Swapped | 794,617 | +0.00106 |

For the changed marks only, reversing the B sign puts both groups in the direction of restoring original order. The change per such mark was +0.20869 at O and -0.05968 at B, a difference of +0.26837 (+0.23781 to +0.29893). Even the two unchanged groups contributed. A five-sample read can include neighboring pulses, and membership depends on short gaps and fractional sample positions. This split locates changes at read positions without identifying a physical cause.

## Controls and limits

| Fresh simulations | O | B | O minus B (95% interval) | Accuracy change in points |
| --- | ---: | ---: | ---: | ---: |
| 10 Hz D2 | +0.03632 | +0.01038 | +0.02594 (-0.01110 to +0.06298) | +0.998 |
| 10 Hz raw | +0.04521 | -0.03667 | +0.08188 (+0.04881 to +0.11495) | +0.073 |
| 12.5 Hz D2 | -0.00987 | +0.00530 | -0.01517 (-0.01908 to -0.01127) | -0.098 |
| 12.5 Hz raw | -0.00510 | +0.00283 | -0.00793 (-0.01085 to -0.00501) | -0.022 |

At 10 Hz on raw samples B offset most of O's contribution. At 12.5 Hz B partially offset a loss at O. Only 1,439 of 147,456 occurrences qualified as O at this rate. There were 2,414 windows without O. Changing the rate changes which marks qualify. On raw samples O still denotes the same positions as for D2 at that rate.

Unrelated pulses gave O minus B of -0.00060 at 10 Hz D2. The paired difference from that control was +0.02654 (-0.01036 to +0.06343). Noise was identical by construction. All nine control shifts passed for each placement, rate, operator and method. No ties in actual choices, exclusions or abstentions.

The exploratory replay on runs 32-63 recovered the four score and accuracy changes from #4850. At 10 Hz D2 the earlier O minus B was +0.03513 (-0.01724 to +0.08750). Runs 64-95 used fresh seeds throughout. Each two-sided 95% Monte Carlo t interval uses 32 paired records in one batch, with equal weights for 96 windows, 16 placements, four read methods and two early placements within a record. The two starts share 47 marks. Rates share schedules. No decision rule changed. Intervals are individual, without multiplicity adjustment.

This simulation gives no evidence about field timing, caller identity or listener behavior. A next test could keep the template, focal pulse and background noise fixed but remove neighboring pulses from each read before normalization. Does the per-mark contrast survive?

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads or recordings.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/overlap-terms/test_terms.py
python3 -I experiments/overlap-terms/terms.py
```

Expect eight tests. Under `Hz 10 D2 first 64` look for `listed O-B 0.0259360 -0.0111048 0.0629768` and `verdict unresolved`. I means raw samples. Method letters give training then test, L for linear and N for nearest. The six helper programs match #4850.

The original replay projections at zero shift matched exactly on runs 32-63. A separate implementation regenerated both batches without importing the experiment programs. The largest absolute discrepancy across 154,140,672 individual term changes was below 3e-14. All unshifted choices agreed. Vote totals and tie counts agreed on all nine shifts.
