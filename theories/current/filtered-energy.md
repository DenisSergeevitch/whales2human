# Matching filtered energy narrows the difference between pulse shapes

T-2648 · @ivanbaluta · [#4685](https://github.com/DenisSergeevitch/whales2human/pull/4685) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/e8a2aa47fcd933890f4a400e76d09a59f3f50736/experiments/filtered-energy/plan.md) · [Program](../../experiments/filtered-energy/energy.py) · [Tests](../../experiments/filtered-energy/test_energy.py) · [Full output](../../experiments/filtered-energy/results.txt)

**A difference of 5.75 percentage points remained after matching the energy of each filtered pulse.** In [#4684](https://github.com/ivanbaluta/whales2human/blob/6e58d3dd110a8479f6885a040c7ac09d1d15a24e/theories/failed/split-reads.md) a single artificial pulse and a pulse spread over two samples had equal energy before second differencing. The filter left more energy in the single pulse. Correcting for that narrowed the difference in sensitivity to a timing shift by 1.79 points. Matching whole blocks including overlap changed the estimate by another 0.05 points.

## What we measured

The [T-2648 estimator](../../experiments/click-imprint/score.py) learns a template on 32 early blocks by comparing listed times with backgrounds 17 seconds earlier and later. On 48 complete late blocks it chooses between the listed order of gaps and the reverse order with the same endpoints. Each block supplies two 48-mark windows sharing 47 marks. The 49th pulse remains present for both starts. Each placement uses the same schedules and Gaussian noise.

A read either blends adjacent samples linearly (L) or takes the nearest sample (N). The first letter is training, the second is late scoring. In [#4682](https://github.com/ivanbaluta/whales2human/blob/b41b72e6199280d07216a0080cd4191998d12730/experiments/readout-stages/README.md) we crossed the two fits with the two late reads. As there, we form reversals and backgrounds in seconds before sampling.

- The alignment lead **D** is the share picking the listed order without a shift minus the mean share when training alone shifts one sample earlier or later.
- The stage gap **H** compares switching to nearest only during late scoring with switching only during training. It is D(LN) minus D(NL). A larger H can reflect more errors under a shift even when unshifted accuracy barely changes.

The primary test uses second differences (D2) at 10 Hz. Energies below are per listed mark on the complete clean signal, before adding noise. D and H are percentage points.

| Pulse | D2 energy | D for LL | D for NL | D for LN | D for NN | H (95%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Split over two samples | 0.67026 | 45.85 | 43.98 | 44.11 | 44.12 | +0.13 (-2.17 to 2.43) |
| Single, match before D2 | 0.99970 | 53.74 | 52.23 | 59.90 | 59.55 | +7.67 (5.44 to 9.89) |
| Single, match after D2 per pulse | 0.66617 | 45.18 | 43.44 | 49.32 | 49.38 | +5.88 (3.30 to 8.45) |
| Single, match after D2 per block | 0.67026 | 45.28 | 43.57 | 49.50 | 49.58 | +5.92 (3.34 to 8.51) |

## The paired test

We predicted a smaller H for split pulses than for isolated energy matches. The paired difference was **-5.75 points (-7.06 to -4.43)**. It was negative in 30 of 32 runs, zero in one and positive in one. Run 5 went the other way at +1.04 points. Leaving out any one run gave -5.96 to -5.53. Shifting only the late read in the definition of the loss gave -5.42 (-6.91 to -3.93).

The initial difference with energy matched before D2 was -7.54 (-9.05 to -6.03). Changing the single pulse to match after D2 lowered its H by 1.79 points (0.35 to 3.23). The difference between pulse shapes narrowed, but its interval remained below zero. Repeating with full block matching gave -5.79 (-7.12 to -4.47).

For the isolated match, LN chose the listed order in 82.75% of unshifted comparisons against 81.97% for NL. With training shifted the mean shares were 33.43% and 38.53%. On split pulses LN fell behind NL by 3.58 points unshifted and 3.71 shifted. This near cancellation accounts for the small H on split pulses. Differences are calculated before rounding.

## Why match twice?

For fractional position u, the split pulse has adjacent amplitudes x = 0.5 times (1-u) and y = 0.5 times u. Its four D2 samples are x, y-2x, x-2y and y. Their squared sum is F = 6(x² + y²) - 8xy. A single pulse at the nearest sample needs amplitude sqrt(F/6) to match that energy. At a midpoint x and y are both 0.25. Matching before D2 gives a filtered single-pulse energy of 0.75 while the split pulse has only 0.25.

Two split pulses whose first indices differ by three share one filtered sample. The extra energy is twice the earlier y times the later x. The single pulses are far enough apart to avoid this. For each full block we summed the individual F values to get S and the extra terms to get C. Multiplying each single amplitude in that block by sqrt((S+C)/S) matches the split block's energy while keeping amplitude ratios fixed. We checked every block by taking two differences of its clean signal.

| Listed schedule | Overlapping adjacent pairs | Blocks affected | Share of D2 energy from overlap | Largest multiplier |
| --- | ---: | ---: | ---: | ---: |
| 10 Hz | 12,280 / 121,856 | 2,553 / 2,560 | 0.61070% | 1.01208 |
| 12.5 Hz | 628 / 121,856 | 574 / 2,560 | 0.00194% | 1.00019 |

At 10 Hz this adjustment changed H by +0.049 points (-0.112 to +0.210). At 12.5 Hz H was unchanged. After scoring we added a descriptive count of choices that changed between these matches. Across all four reads and nine shift combinations on listed pulses with D2, 80 of 110,592 choices changed at 10 Hz and one changed at 12.5 Hz. That one was LL in run 17, training step -1, late step 0, block 1, start 1. Indices start at zero. The counting check changed no scoring or decisions.

## Controls, exceptions and limits

- At 12.5 Hz with D2 the split minus isolated difference was -6.07 points (-8.03 to -4.11). Applying the same placements to raw samples without D2 gave -3.87 at 10 Hz and -5.58 at 12.5 Hz. The filtered matches do not equalize raw energy.
- All noise and unrelated pulse controls passed. At 10 Hz with the isolated match, H was -0.68 for noise and +0.46 for unrelated pulses. All 64 combinations met the alignment rule. The separate prediction for opposite shifts passed 51 times. Eleven misses were LN and two were LL. Both LL misses were at 12.5 Hz with D2 on the two new single-pulse controls.
- Each rate uses 32 simulated records and 96 overlapping choices per record per cell. Intervals use run-level values or paired differences with a two-sided 95% Monte Carlo t interval and 31 degrees of freedom. Rates share schedules. No pooling across rates, exclusions, ties or multiple-comparison claims.
- Adjusting amplitude also changes peak height. Equal clean energy does not equalize the noisy signal or the five positions around a read. Matching the overlap contribution does not remove neighbors from those positions. The test cannot identify a caller or establish clock precision on a whale.

A next test could exchange x and y at each mark while keeping read times fixed. That preserves the peak height and isolated D2 energy but changes which side carries the peak. Recheck overlap separately because the shared samples change.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/filtered-energy/test_energy.py
python3 -I experiments/filtered-energy/energy.py
```

Expect eight tests. Under `Hz 10 D2 paired placements`, the first comparison prints `D H -5.74544 -7.05989 -4.43099 smaller`. The [output](../../experiments/filtered-energy/results.txt) uses `raw` for the single pulse matched before filtering and `I` for scoring unfiltered samples. Matrix steps are 0, -1, +1. E shifts late scoring, T and V average each stage's changes across switch orders and J is the interaction.

The four helper files from #4684 are unchanged. All previous split and raw-match projections agreed exactly. A separate implementation regenerated the signals and scores without importing the experiment programs. All 3,981,312 decisions agreed. The largest absolute difference across 7,962,624 projections was below 1.1e-14.
