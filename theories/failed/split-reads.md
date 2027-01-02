# Splitting a pulse weakens the difference between training and late reads

T-2648 · @ivanbaluta · [#4684](https://github.com/DenisSergeevitch/whales2human/pull/4684) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/36ca2209b123450a19ab14559fc3162c8e737b16/experiments/split-reads/plan.md) · [Program](../../experiments/split-reads/split.py) · [Tests](../../experiments/split-reads/test_split.py) · [Full output](../../experiments/split-reads/results.txt)

**The primary prediction failed.** With a pulse on one sample, switching off interpolation only during late scoring gave an alignment lead 8.41 percentage points above switching it off only during training. With the same pulse spread across two samples the difference was **0.13 points** (95% Monte Carlo interval -2.17 to 2.43). The planned minimum was 5 points with the interval above zero. All four reads still favored alignment.

This result is for second differences at 10 Hz. On raw samples the difference still cleared the threshold at both rates.

## The four reads

We reused the artificial schedules and noise of [#4653](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/README.md) and [#4682](https://github.com/ivanbaluta/whales2human/blob/b41b72e6199280d07216a0080cd4191998d12730/experiments/readout-stages/README.md). If a mark falls a fraction u of the way to the next sample, add 0.5 times (1-u) to the first sample and 0.5 times u to the next on one axis. For example, a quarter of the way across gives 0.375 and 0.125. The amplitudes carry timing information even if the estimator later reads whole samples.

The [T-2648 estimator](../../experiments/click-imprint/score.py) learns from 32 early blocks against backgrounds 17 seconds earlier and later. In 48 late blocks it chooses between the listed rhythm and its gaps in reverse order, holding the endpoints fixed. Each block has two overlapping starts of 48 marks out of 49. The entire window is available before scoring. We form backgrounds and reversals in seconds first.

L blends adjacent samples linearly and N reads the nearest sample. The first letter is the training read and the second is the late read for both candidates. We cross the same two fitted templates with the same two sets of late vectors at each shift. Each entry below uses the split pulse, second differences (D2) and 10 Hz. A step is 100 ms.

| Training / late | Listed order at zero shift | Training -1 | Training +1 | Alignment lead D, points (95%) |
| --- | ---: | ---: | ---: | ---: |
| LL, both linear | 87.04% | 42.84% | 39.55% | 45.85 (42.62 to 49.07) |
| NL, nearest in training | 87.34% | 45.87% | 40.85% | 43.98 (40.84 to 47.11) |
| LN, nearest in late scoring | 83.76% | 40.43% | 38.87% | 44.11 (40.67 to 47.55) |
| NN, both nearest | 85.09% | 43.88% | 38.05% | 44.12 (40.67 to 47.58) |

D subtracts the mean of the two training-only shifts from the unshifted share. The stage gap H is D for LN minus D for NL. **Two losses nearly cancel.** Compared with NL, LN lost 3.58 points at zero shift (-5.22 to -1.94) and 3.71 points with training shifted (-5.60 to -1.83). Their difference is +0.13. Similar alignment leads can hide different recognition rates.

The order of the switches also matters for describing the estimates. Switching training to nearest changed D by -1.87 points with linear late reads and +0.02 with nearest late reads. The corresponding changes for switching late reads were -1.74 and +0.15. Averaging the two orders gave training -0.93 and late scoring -0.80. The interaction was +1.89 (-0.04 to 3.82). Neither stage showed a uniform gain.

## Did the smaller raw energy explain the drop?

Each comparison below uses the same random draws. We compared the split pulse with three single pulses on the nearest sample. For split amounts x and y, the last control puts sqrt(x squared + y squared) at that sample. This matches the energy of each mark before noise or filtering. The middle control uses the fixed amplitude 0.5 times sqrt(2/3) from [#4665](https://github.com/ivanbaluta/whales2human/blob/0914c63727980f2087833eb3d26377a53aa83ba6/experiments/nearest-pulse/README.md).

| Placement at 10 Hz | Mean raw energy | Mean peak | H on D2, points | Paired H, split minus single (95%) |
| --- | ---: | ---: | ---: | ---: |
| Split | 0.166617 | 0.37487 | +0.13 | reference |
| One sample, same total | 0.250000 | 0.50000 | +8.41 | -8.28 (-10.40 to -6.17) |
| One sample, lower amplitude | 0.166667 | 0.40825 | +7.85 | -7.71 (-9.21 to -6.22) |
| One sample, energy matched per mark | 0.166617 | 0.40574 | +7.67 | -7.54 (-9.05 to -6.03) |

The gap was smaller even at equal raw energy. All 12 paired comparisons across three single pulses, two rates and two operators had intervals below zero. Peak size, the distribution of timing information and energy after D2 can still differ.

## Where the prediction held and where it failed

| Split pulse | H, points (95%) | H if only the late read shifts | Planned stage rule on D |
| --- | ---: | ---: | --- |
| 10 Hz, D2 | +0.13 (-2.17 to 2.43) | +1.69 | Neither |
| 12.5 Hz, D2 | +0.96 (-1.35 to 3.27) | -0.50 | Neither |
| 10 Hz, raw | +5.22 (2.79 to 7.66) | +5.96 | Late |
| 12.5 Hz, raw | +5.84 (3.62 to 8.07) | +6.02 | Late |

The 5 point requirement applies to the estimate. The interval must exclude zero in the same direction. At 12.5 Hz on D2, exchanging the shifted stage reversed the sign, with both intervals crossing zero. Neither result establishes equality.

- In the primary comparison H was positive in 15 runs, zero in one and negative in 16. Leaving out any one run gave -0.25 to +0.47 points. Run 0 gave -1.04. At zero shift LN gained 131 choices and lost 241 against NL. In run 0 the first loss was block 0, start 1 and the first gain was block 7, start 0. Indices start at zero.
- Noise alone gave H of -0.68 and unrelated pulses with the same counts, block schedule and gap law gave -0.47. All controls met the neutrality rules. Alignment passed in all 64 combinations. Both opposite shifts scored at most 45% and below both controls for all 16 split combinations.
- The opposite-shift prediction failed in five single-pulse combinations, all LN. At 12.5 Hz on D2 it failed with each single pulse. The per-mark energy control also missed at 10 Hz on D2 and 12.5 Hz on raw samples. The [output](../../experiments/split-reads/results.txt) includes all matrices, paired intervals and first contrary examples.
- Each interval uses paired runs or single-method run means and a two-sided t critical value with 31 degrees of freedom. The 32 simulations per rate each supply 96 comparisons per cell. Those 3,072 choices overlap and do not count as independent trials. Rates share schedules. Intervals describe each contrast separately. No exclusions, ties or changes to the decision rules.

These artificial records cannot establish a field clock, a caller or a response. A useful next test would match the energy of each isolated pulse **after** second differencing and check whether neighboring filtered pulses overlap.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/split-reads/test_split.py
python3 -I experiments/split-reads/split.py
```

Expect seven tests, two lines reading `stage neither by rule`, fourteen reading `stage late` and twelve reading `gap smaller`. Matrices print training rows and late columns, each in order 0, -1, +1. E shifts only late scoring. T and V average training and late changes over the two switch orders. J is their interaction.

The four helper files from #4682 are unchanged. All split LL projections from #4653 and all original projections from #4682 matched exactly. A separate implementation regenerated the signals and fits without importing the experiment programs. All 3,981,312 choices agreed. The largest absolute discrepancy across 7,962,624 projections was below 1e-14.
