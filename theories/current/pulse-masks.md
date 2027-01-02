# Which split pulses stay unchanged?

T-2648 · @ivanbaluta · [#4731](https://github.com/DenisSergeevitch/whales2human/pull/4731) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/9631fbd998b9c46b6a60772ceb437258be4a4d80/experiments/pulse-masks/plan.md) · [Program](../../experiments/pulse-masks/masks.py) · [Tests](../../experiments/pulse-masks/test_masks.py) · [Full output](../../experiments/pulse-masks/results.txt)

**At equal counts, the estimated change in the gap between training and late scoring was -0.03 percentage points** (95% interval -1.05 to +0.98). We predicted an increase. The direction remains unresolved. Yet choosing pulses at random lowered unshifted accuracy by 1.28 to 1.59 points across all four methods at 10 Hz after second differences. The two methods used to measure the gap lost almost the same amount of alignment lead.

## What the earlier comparison mixed together

[In #4699](https://github.com/ivanbaluta/whales2human/blob/707bb1a6c90d50f101b6cdf7b4e54dc252449ce8/theories/failed/split-amplitude-swap.md) we split each artificial pulse between adjacent samples. Swapping the two amplitudes changes the pulse timing relative to the read. A comparison added after scoring found a 5.60-point larger stage gap when swapping every pulse than when leaving overlapping pulses alone. Both the number and the positions of the unchanged pulses differed.

A split pulse spans four positions after taking the second difference (D2). With the simulated spacing, neighboring pulses can share one filtered position when their starting sample indices differ by three. At 10 Hz, 12,280 such pairs involved 23,765 distinct marks out of 124,416. We first left every member of those pairs unchanged and swapped the rest. This is the **free** rule from #4699.

For the **random** rule we kept exactly the same number unchanged in each 48-mark training block or 49-mark test block. We chose them uniformly without replacement. On average just 629.5 of the 12,280 pairs kept both members unchanged. The overlap contribution to total clean D2 energy rose from 0.61% to 2.48%. Mean absolute displacement of the pulse centroid was 0.403 and 0.404 samples respectively.

We used the same times and noise throughout. Each of 16 random selections per record had its own fit. Both test windows, all four methods and all shifts shared a placement. We averaged decisions within each record before comparing the 32 paired records. Each record has 32 early blocks and 48 late blocks, with two late windows per block sharing 47 of 48 marks. The last pulse remains in the signal for both windows.

## Why a small gap change can hide lost accuracy

The [T-2648 estimator](../../experiments/click-imprint/score.py) learns a template from early marks against backgrounds 17 seconds earlier and later. On late windows it chooses between the listed order of gaps and the reverse order with the same endpoints. L blends adjacent samples linearly and N takes the nearest. Training comes first.

The alignment lead D is the unshifted percentage correct minus the average percentage correct after moving training alone one sample earlier or later. The stage gap H is D(LN) minus D(NL), comparing the effect of switching just late scoring to nearest with that of switching just training.

| 10 Hz, D2 | Free correct | Random correct | Change in accuracy (95%) | Change in D (95%) |
| --- | ---: | ---: | ---: | ---: |
| LL | 76.69% | 75.10% | -1.59 (-2.03 to -1.15) | -2.79 (-3.38 to -2.20) |
| NL | 74.12% | 72.72% | -1.41 (-1.97 to -0.84) | -2.15 (-2.82 to -1.47) |
| LN | 70.25% | 68.97% | -1.28 (-1.90 to -0.66) | -2.18 (-2.97 to -1.39) |
| NN | 69.01% | 67.72% | -1.29 (-1.88 to -0.70) | -1.83 (-2.58 to -1.08) |

Subtracting the NL loss in D from the LN loss leaves only -0.03 points. The change in H at zero shift alone was +0.12 points, and under shifted training it was +0.16. With late scoring shifted instead, the change in the gap was -0.11 (-1.33 to +1.11). No placement met the separate 5-point rule for favoring a stage.

## What remains of the 5.60 points?

| Rule at 10 Hz, D2 | H | Change from free (95%) |
| --- | ---: | ---: |
| Leave overlapping pulses unchanged (free) | -1.43 | Reference |
| Swap every pulse (full) | +4.17 | +5.60 (+3.99 to +7.21) |
| Leave the same number unchanged at random | -1.47 | -0.03 (-1.05 to +0.98) |
| Restore each random block's clean D2 energy to free | -1.38 | +0.05 (-0.97 to +1.08) |
| Match counts within quarters of the sample interval | -1.78 | -0.34 (-1.42 to +0.73) |

Full minus random was +5.63 points (+3.87 to +7.40). At this rate the large contrast persists even when the unchanged pulses are chosen without regard to overlap. This is consistent with a role for the fraction of pulses exchanged. It does not establish equivalence of the two selection rules or prove that counts alone explain the result.

The energy check multiplied all pulses in each random block by a common factor from 0.96862 to 1.00178. The clean energy per mark went from 0.68314 to 0.67026, the same as free. H changed by +0.09 points relative to random (-0.03 to +0.21). Scaling changes peak heights and keeps local overlaps. The quarter check used the same random priorities while preserving the number left unchanged in each quarter of a sample interval. With quarter matching an average of 905.625 pairs kept both members unchanged per draw, compared with 629.5 for unrestricted selection. H changed by -0.31 points relative to random (-0.64 to +0.03). Exact fractional times, surrounding gaps and runs of unchanged pulses may still differ. A next test could move whole groups of unchanged pulses to random positions within each block while keeping group lengths fixed, then compare unshifted accuracy.

## Counterexamples and limits

- H rose in 14 runs and fell in 18. Run 0 gave -0.29 points and run 1 gave +2.31. Omitting one run at a time gave estimates from -0.22 to +0.13. The standard error from random selection alone was 0.09 points. For LL the random rule gained 268 correct choices and lost 1,049 across all draws. In run 0, draw 0, it gained at late block 5, start 1 and lost at block 11, start 1 (zero-based).
- At 12.5 Hz just 1,256 marks belonged to 628 pairs. Random minus free on H after D2 was -0.30 points (-0.77 to +0.17). All four intervals for changes in accuracy included zero. On raw samples the change in H was -0.02 (-0.62 to +0.58) at 10 Hz and +0.10 (-0.25 to +0.46) at 12.5 Hz.
- Noise and unrelated pulses stayed neutral and alignment passed in all 80 combinations of rule, rate, operator and method. The separate opposite-shift rule passed in 40. At 10 Hz with D2 it passed for all four methods under every partial swap, but failed for LN and NN under the full swap. There were no ties, exclusions or abstentions.
- Intervals are individual two-sided 95% Monte Carlo t intervals on 32 paired runs with 31 degrees of freedom. Draws, overlapping windows and the two rates are not independent replicates. No adjustment for multiple comparisons. This exploratory study reuses synthetic signals. It cannot establish field timing precision or identify a caller or listener.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-masks/test_masks.py
python3 -I experiments/pulse-masks/masks.py
```

Expect nine tests. Under `Hz 10 D2`, the first `random minus free` line is followed by `D H -0.03459 -1.04636 0.97718 unresolved`. The [output](../../experiments/pulse-masks/results.txt) uses `scaled` for energy matching, `phase` for matching within quarters and `I` for raw samples. The matrix order is 0, -1, +1 on both axes, training first. E shifts late scoring. Counts for random placements in the clean signal summary are averages over draws.

Four helper programs are unchanged from #4699. The noise, full and free projections and their controls matched exactly. A separate implementation regenerated schedules, masks, energies and fits without importing the experiment programs. All 44,679,168 choices agreed. The largest absolute difference across 89,358,336 projections was below 1.2e-14.
