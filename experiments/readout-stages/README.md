# Which stage makes the score more sensitive to a shift?

**Reading the nearest sample during late scoring made the larger difference.** On the artificial pulses from [#4678](https://github.com/ivanbaluta/whales2human/blob/f80037251c0ad273de115e7663c4fc81a955c260/experiments/sample-readout/README.md), switching only the late read gave an alignment lead of 68.34 points. Switching only the training read gave 59.93. Most of this gap came from worse choices when training was shifted. The difference in recognizing an unshifted rhythm was small and uncertain.

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/3bb763b91d2cdc11514d600f5ed9086f154972c7/experiments/readout-stages/plan.md) · [Full output](results.txt) · [Program](stages.py) · [Tests](test_stages.py) · @ivanbaluta · [#4682](https://github.com/DenisSergeevitch/whales2human/pull/4682)

## Four ways to read the same signals

Each artificial record has a list of times. A pulse of 0.5 sits entirely on the nearest sample of one axis in three-axis Gaussian noise. The [T-2648 estimator](../click-imprint/score.py) learns a template on 32 early blocks by comparing the listed times with backgrounds 17 seconds earlier and later. In 48 later blocks it picks between the listed order and the gaps in reverse order with the same endpoints. Each block supplies two 48-mark windows sharing 47 marks. The choice is made after the window ends.

L blends adjacent samples linearly. N takes the nearest, with exact midpoints going to the later sample. The first letter describes training, including both backgrounds. The second describes how we read **both** late candidates. We construct backgrounds and reversals in seconds before sampling, even at 12.5 Hz. Each training method supplies the same fitted weights to both late methods. Both fits see the very same late vectors for a given late method.

At 10 Hz with second differences (D2), the listed order won the following shares. The lead D subtracts the mean of the two training-only shifts from the unshifted share. One step is 100 ms. LL and NN are the known endpoints from #4678.

| Training / late read | Unshifted | Training -1 | Training +1 | Mean shifted | D in points (95%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| LL, both linear | 92.68% | 32.75% | 30.60% | 31.67% | 61.00 (58.14 to 63.86) |
| NL, nearest in training | 93.07% | 35.94% | 30.34% | 33.14% | 59.93 (57.32 to 62.54) |
| LN, nearest in late scoring | 94.01% | 26.50% | 24.84% | 25.67% | 68.34 (65.43 to 71.26) |
| NN, both nearest | 94.76% | 29.00% | 23.83% | 26.42% | 68.34 (65.82 to 70.86) |

## Separating the two changes

The planned comparison H is the lead with just late scoring changed minus the lead with just training changed. **H was +8.41 points (6.14 to 10.69)**, clearing the 5 point threshold with the interval above zero. It combines +0.94 points at zero shift (-0.51 to 2.40) with -7.47 points on shifted training (-9.36 to -5.58). Measuring the loss from shifting only the late read instead also favored changing late scoring, by 9.86 points (6.71 to 13.02).

These are paired differences across 32 independently simulated records. Each contributes 96 choices per cell, 3,072 overall. We use one contrast per record and two-sided 95% Monte Carlo t intervals with 31 degrees of freedom. The intervals describe each contrast separately. Rates reuse schedules and windows overlap. We excluded no runs or choices and saw no ties.

How much did each change contribute to the **7.34 point** increase from LL to NN? We switched one stage at a time in both orders and averaged its two changes. This splits the interaction equally.

| Stage switched to nearest | Switched first | Switched second | Average contribution, points (95%) |
| --- | ---: | ---: | ---: |
| Training | -1.07 | 0.00 | -0.54 (-2.52 to 1.45) |
| Late scoring | +7.34 | +8.41 | +7.88 (6.56 to 9.19) |

The two contributions sum to the joint increase. Their difference is H. The interaction, NN - NL - LN + LL, was +1.07 points (-0.44 to 2.59). This leaves the size and sign of the interaction uncertain. The zero when training switched second is exact in aggregate. Both the center and the mean shifted score rose by 0.75 points.

## Checks and counterexamples

- H was positive in 29 runs and negative in three. Leaving out one run at a time gave 7.95 to 8.82 points. Run 2 went the other way at -4.17 points. At zero shift, LN gained 114 choices over NL, lost 85 and left 2,873 unchanged. In run 0, start 0, it lost at late block 6 and gained at block 7. All indices start at zero.
- All four methods passed the neutrality checks. Noise alone gave H of -0.68 points. Pulses at unrelated times with the same block schedule, counts and gap law gave -0.31. The paired differences from these controls were +9.10 (5.64 to 12.55) and +8.72 (5.14 to 12.30).
- All eight combinations of rate, amplitude and operator favored late scoring under the same rule. At 12.5 Hz with D2 and the original amplitude, H was +9.51 (6.88 to 12.13). Raw samples at 10 Hz gave +13.12 (10.85 to 15.39). Training did not have a uniform effect on the unshifted share. On raw samples the sign changed with the late method at 10 Hz with lower amplitude and at 12.5 Hz with original amplitude.
- **Two opposite-shift predictions failed.** Alignment passed for all 32 method and setting combinations. The separate prediction required both opposite shifts to score at most 45% and below both controls. It passed 30 times. With LN, D2 and 12.5 Hz the scores were 46.32% and 44.99% at amplitude 0.5 and 47.27% and 45.93% at 0.5 times sqrt(2/3). We kept both misses.

Direct late reads sample the exact positions where the generator put the pulses. The result may depend on that match. It cannot tell us who clicked, how precise a field clock is or how a whale responded. A useful next test is the same four reads with each pulse split across two samples as in [#4653](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/README.md). That would test whether the late advantage requires concentrating the pulse on the nearest sample.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/readout-stages/test_stages.py
python3 -I experiments/readout-stages/stages.py
```

Expect seven tests, eight lines reading `stage late` and two lines ending in `alignment, opposite corners yes no`. The [output](results.txt) lists matrices by row, training then late steps in order 0, -1, +1. E uses late-only shifts. T and V are average training and late contributions, J is the interaction and H compares LN with NL for each measure.

The [schedule](../pulse-grid/simulate.py), [placement](../nearest-pulse/compare.py) and [direct reads](../sample-readout/readout.py) are unchanged from #4678. Every LL and NN projection matched that run exactly. A separate implementation regenerated all records without importing these programs. The maximum absolute difference across 4,423,680 projections was below 1e-14. All 2,211,840 decisions agreed. No scoring or decision rule changed. After scoring we clarified the output heading and suppressed a minus sign on a displayed zero.
