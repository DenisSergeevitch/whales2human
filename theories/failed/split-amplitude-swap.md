# Swapping the two pulse amplitudes widened the gap at 10 Hz

T-2648 · @ivanbaluta · [#4699](https://github.com/DenisSergeevitch/whales2human/pull/4699) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/ba6432bbc5e310c93911c788fe2afc42ccfa8dfc/experiments/pulse-swap/plan.md) · [Program](../../experiments/pulse-swap/swap.py) · [Tests](../../experiments/pulse-swap/test_swap.py) · [Full output](../../experiments/pulse-swap/results.txt)

**We predicted a smaller gap between the effects of changing training and changing late scoring. It grew by 4.04 percentage points** (paired 95% interval +1.03 to +7.05). All four methods became worse at recognizing the original rhythm. The method that read the nearest sample only in training lost more than the one that did so only at test time. This result is specific to second differences at 10 Hz in these simulations.

## What changed

[In #4685](https://github.com/ivanbaluta/whales2human/blob/50e7032d79d638c0e940e7a10b41e75d18dd9893/theories/current/filtered-energy.md) single and split pulses still gave different results after matching energy. Here each mark lies a fraction u of the way between two samples. The original puts 0.5 times (1-u) on the left and 0.5 times u on the right. Exchanging these puts the smaller raw contribution at the nearest sample except at a midpoint. It moves the amplitude centroid by 1-2u samples while preserving peak height and the energy of each isolated pulse before and after second differencing (D2). The five positions read after D2 mix neighboring samples.

We swapped only the artificial contributions, in both training and test. We held the noise, times, reads, backgrounds and alternatives fixed and refitted each time. The [T-2648 estimator](../../experiments/click-imprint/score.py) fits 32 early blocks against backgrounds 17 seconds earlier and later. On 48 late blocks it chooses between the original and reversed order of the gaps, keeping both endpoints. Each block supplies two 48-mark windows sharing 47 marks. Both starts see all 49 planted pulses.

L blends the adjacent samples linearly. N takes the nearest. Training comes first in each pair. The alignment lead D is the unshifted percentage correct minus the average after moving training alone one sample earlier or later. Following [#4682](https://github.com/ivanbaluta/whales2human/blob/b41b72e6199280d07216a0080cd4191998d12730/experiments/readout-stages/README.md), the stage gap H is D(LN) minus D(NL). A larger gap can occur when both leads fall.

| 10 Hz, D2 | Correct before | Correct after | D before | D after | Change in D (95%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| LL | 87.04% | 75.39% | 45.85 | 28.30 | -17.55 (-21.69 to -13.40) |
| NL | 87.34% | 71.42% | 43.98 | 24.38 | -19.60 (-24.51 to -14.68) |
| LN | 83.76% | 71.58% | 44.11 | 28.55 | -15.56 (-20.54 to -10.58) |
| NN | 85.09% | 69.60% | 44.12 | 27.02 | -17.11 (-22.41 to -11.80) |

H went from +0.13 to +4.17 points. The LN minus NL difference at zero shift increased by 3.74 points (+1.40 to +6.09), while the corresponding difference under shifted training changed by -0.29 (-2.20 to +1.62). After swapping, LN and NL were only 0.16 points apart at zero shift. Neither original nor swapped reached the separate 5-point threshold for favoring a stage. After the swap, changing the training read reduced D by 3.92 points with linear late scoring and 1.53 with nearest late scoring. The interaction was +2.39 (+0.48 to +4.30).

## Does overlap explain the increase?

Only consecutive pulse starts three samples apart can share a D2 sample. At 10 Hz this happened for 12,280 of 121,856 listed pairs in 2,553 of 2,560 blocks. The overlap contribution rose from 0.61% to 3.00% of the clean filtered energy. We tested two ways of limiting its influence.

| Placement at 10 Hz, D2 | Energy per mark | H | Change from original (95%) |
| --- | ---: | ---: | ---: |
| Original | 0.67026 | +0.13 | Reference |
| Swap every mark | 0.68676 | +4.17 | +4.04 (+1.03 to +7.05) |
| Swap and restore each block's energy | 0.67026 | +4.10 | +3.97 (+1.02 to +6.93) |
| Swap only marks free of overlap | 0.67026 | -1.43 | -1.56 (-4.29 to +1.16) |

Restoring each block's energy changed H by -0.07 points (-0.36 to +0.23) relative to the full swap. The increase survived this correction. Scaling changes peak height and leaves the local overlap in place.

Leaving both members of every overlapping pair untouched allowed 100,651 of 124,416 marks to swap. The increase was no longer clear. **After scoring** we added a direct paired comparison of the full and partial swaps. Full minus partial was +5.60 points (+3.99 to +7.21). This changes which marks swap and how many, and may mix different pulse shapes in one fit. It cannot isolate an overlap mechanism. A useful next control would keep the same number of marks unchanged in each block and choose them at random. No scoring or decision rule changed.

## Where the prediction and the reversal fail

- Of 32 paired runs, H rose in 20, fell in 11 and stayed equal in one. Run 0 gave +11.98 points and run 1 gave -3.13. Omitting any one run left the mean between +3.61 and +4.52. For LN at zero shift the swap gained 289 correct choices and lost 663. It lost at run 0, late block 0, start 0 and gained at run 0, block 6, start 0 (zero-based).
- Moving late scoring instead of training gave a less certain change of +2.28 points (-0.91 to +5.47). With D2 at 12.5 Hz the full swap changed H on D by -1.11 (-4.54 to +2.32). Only 628 pairs then shared a filtered sample. On raw samples the changes were -0.42 (-3.96 to +3.11) at 10 Hz and -2.41 (-5.58 to +0.76) at 12.5 Hz. These intervals leave the direction open.
- Noise and unrelated schedules stayed neutral and alignment passed for all 64 combinations of placement, read, operator and rate. The separate prediction for opposite shifts passed in 33. It failed for LN and NN after swapping at 10 Hz with D2.
- This is exploratory reuse of the same synthetic records. Intervals are individual two-sided 95% Monte Carlo t intervals across the 32 paired fits (31 degrees of freedom). The 96 choices within a run overlap. Rates share schedules. We did not pool choices or rates, exclude runs or adjust for multiple comparisons. There were no ties. No whale recordings enter this test. It gives no field clock precision or evidence about callers or listeners.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-swap/test_swap.py
python3 -I experiments/pulse-swap/swap.py
```

Expect seven tests. Under `Hz 10 D2 paired placements` the first comparison prints `D H 4.03646 1.02554 7.04737 larger`. In the [output](../../experiments/pulse-swap/results.txt), `block` restores each block's energy, `free` leaves marks with overlapping D2 support alone and `I` reads raw samples. Matrix rows and columns follow 0, -1, +1. E shifts late scoring. T and V average the training and late changes across switch orders. J measures their interaction.

Four helpers are unchanged from #4685. All original split and control projections matched exactly. A separate implementation regenerated the signals and fits without importing the experiment programs. All 3,981,312 choices agreed. The largest absolute difference across 7,962,624 projections was below 1.1e-14.
