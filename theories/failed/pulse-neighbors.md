# Neighboring pulses raised the per-mark contrast at 10 Hz

T-2648 · @ivanbaluta · [#4914](https://github.com/DenisSergeevitch/whales2human/pull/4914) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/3c111530a69be941d182437256d6b6e618acdabd/experiments/pulse-neighbors/plan.md) · [Program](../../experiments/pulse-neighbors/neighbors.py) · [Tests](../../experiments/pulse-neighbors/test_neighbors.py) · [Full output](../../experiments/pulse-neighbors/results.txt)

**The prediction failed.** We expected the positive contrast from [#4909](https://github.com/ivanbaluta/whales2human/blob/6f8168ef90d821eed7f296ea8ae163bfb3888676/theories/current/overlap-terms.md) to survive when each test read contained only its own pulse and the same noise. On 32 fresh simulations at 10 Hz after second differences, the isolated contrast was negative. The full contrast itself had an uncertain sign. Adding the neighbors raised the contrast in every simulation.

## One pulse at a time

A synthetic pulse splits across two adjacent samples. After second differences (D2), two pulses starting three samples apart can share a filtered sample. We labeled both members of each such pair **O** and all other marks **B** before cutting windows. A single five-sample read can also pick up nearby pulses outside these pairs.

At placement F, O marks keep their two amplitudes in the original order and B marks swap them. Placement G moves the groups kept in order within a block, preserving their lengths and order. The [T-2648 template](../../experiments/click-imprint/score.py) is fitted on complete early blocks. For each fixed template, we measure how the dot product at a listed late mark changes from G to F. The contrast is the mean change per O occurrence minus that per B occurrence within a simulated record.

We repeated each late read with the same noise samples and just the focal pulse in its actual order. We removed every other pulse **before** filtering, interpolation and vector normalization. We kept both early templates, group labels, placements and read times fixed. The following table gives projection units per mark, with paired 95% intervals in the last column.

| Fresh 10 Hz D2 simulations | O | B | O minus B |
| --- | ---: | ---: | ---: |
| Complete signal C | +0.11958 | +0.03506 | +0.08452 (-0.04936 to +0.21841) |
| Isolated reads S | -0.14514 | +0.03253 | -0.17766 (-0.31944 to -0.03589) |
| Neighbor effect H = C - S | +0.26471 | +0.00253 | +0.26218 (+0.23408 to +0.29028) |

C was positive in 18 of 32 records and S in 11. The data do not establish a reversal from a positive full contrast. H was positive in 32 of 32. Its interval is narrower because we subtract within the same record. Leaving out one record at a time gave mean H from +0.25681 to +0.26754. Counting each of the 49 marks just once per block gave +0.26135 (+0.23340 to +0.28930).

The ordinary full-signal choice between the listed rhythm and the reversed gaps improved from 71.24% to 72.44% (+1.196 percentage points, +0.929 to +1.463). The listed score rose by 0.05076 units. The **total** O and B contributions were +0.02252 and +0.02824, a difference of -0.00572 (-0.04705 to +0.03561). That comparison uses 48 as the common denominator. Each isolated read comes from a different signal, so we assign no recognition accuracy to their collection.

## Where the difference enters

The orientation of the focal pulse stayed the same in F and G for some marks. These had exactly zero isolated change but contributed +0.03052 (+0.02693 to +0.03412) to H on the full signal. Marks that changed order contributed +0.23166 (+0.20672 to +0.25659). Both parts use the original group counts.

Two examples from run 96 with linear training and test, early F and draw 0 show why the sign can vary. All indices start at zero.

- In block 0, O mark 13 kept its orientation. Its term increased by 0.69711 with neighbors and stayed fixed in isolation.
- In block 16, O mark 4 changed orientation. Its term fell by 0.21195 with neighbors but rose by 0.06389 in isolation.

F restores some O pulses and swaps some B pulses. We therefore also read every isolated pulse in both orientations and subtracted swapped from original in **both** groups. This gave -0.18783 at O and -0.17573 at B, a smaller difference of -0.01209 (-0.02252 to -0.00167). Direction and frequency of swaps matter when interpreting S. The effect of neighbors on the fitted score includes normalization and depends on the read method. H ranged from +0.17878 with two nearest reads to +0.35054 with two linear reads.

## Controls and counterexamples

| Fresh simulations | C | S | H (95% interval) |
| --- | ---: | ---: | ---: |
| 10 Hz D2 | +0.08452 | -0.17766 | +0.26218 (+0.23408 to +0.29028) |
| 10 Hz raw | +0.13449 | +0.08900 | +0.04549 (+0.01845 to +0.07254) |
| 12.5 Hz D2 | -0.78075 | -0.71460 | -0.06615 (-0.12422 to -0.00808) |
| 12.5 Hz raw | -0.30563 | -0.31600 | +0.01036 (+0.00309 to +0.01764) |

At 12.5 Hz after second differences the estimated effect of neighbors was negative. Changing the rate also changes membership. At 10 Hz, 14,208 of 75,264 marks belonged to O, including 472 shared members counted once. The two starts produced 28,105 O occurrences out of 147,456 (19.06%). At 12.5 Hz there were only 1,401 O occurrences (0.95%). We kept all windows, including 14 without O at 10 Hz and 2,416 at 12.5 Hz. Every record contained both groups.

Unrelated pulses used an independent schedule and the same listed read times. For isolated reads we retained the unrelated pulse of the same ordinal index even when it missed the read. At 10 Hz D2 this gave H = +0.00015 (-0.00813 to +0.00844). The paired listed minus unrelated H was +0.26203 (+0.23262 to +0.29144). The corresponding isolated contrast after subtracting the control was -0.17893 (-0.32068 to -0.03717). All nine natural noise and unrelated shifts passed the planned controls. No ties, exclusions or abstentions.

The exploratory replay on runs 64-95 reproduced the four full per-mark contrasts, window contribution differences and accuracy changes from #4909. At 10 Hz D2 the earlier C was +0.17823, S was -0.05035 (-0.17189 to +0.07118) and H was +0.22858 (+0.20709 to +0.25006). The positive full contrast in that batch did not clear the same interval check on fresh runs 96-127.

## Limits and next test

Each two-sided 95% Monte Carlo t interval uses 32 paired records within one batch. We averaged across 16 placements, two early templates and four methods, pooling occurrences by group over 96 windows from 48 blocks per record. The two starts share 47 marks. Rates share schedules. No decision rule changed. These are individual intervals without multiplicity adjustment.

Isolation affects late reads only. Early fits still contain neighbors. The result concerns this synthetic scoring procedure and gives no evidence about whale behavior or field timing. A next test could restore only earlier or only later pulses to each isolated read, compare their effects in both orders and measure their interaction.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-neighbors/test_neighbors.py
python3 -I experiments/pulse-neighbors/neighbors.py
```

Expect eight tests. Under `Hz 10 D2 first 96` look for `S O-B -0.1776634 -0.3194368 -0.0358900` and `H O-B 0.2621841 0.2340843 0.2902838`. I means raw samples. L and N mean linear and nearest, training first. Seven helper programs are unchanged from #4909.

Every full read was reconstructed from eight raw samples. Direct filtering of the complete noise record with one pulse confirmed both isolated orientations at three positions on each schedule and rate. A separate implementation regenerated both batches without importing the experiment programs. Across 154,140,672 full and as many isolated term changes, the largest absolute discrepancy was below 3e-14. All real unshifted choices agreed. Vote totals and tie counts agreed on all nine shifts.
