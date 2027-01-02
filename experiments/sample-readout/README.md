# Does the alignment effect need interpolation?

**No, for these artificial pulses.** At 10 Hz the estimator picked the planted order in 94.76% of unshifted comparisons when it read samples directly, up from 92.68% with linear interpolation in [#4665](https://github.com/ivanbaluta/whales2human/blob/0914c63727980f2087833eb3d26377a53aa83ba6/experiments/nearest-pulse/README.md). Moving only the training read by one sample cut that share to 29.00% or 23.83%. Moving both reads together restored it. The effect also survived when all timing operations after initial rounding used integer indices.

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/04d1e6b9a9822252fe0107d163e239d1586f070c/experiments/sample-readout/plan.md) · [Full output](results.txt) · [Program](readout.py) · [Tests](test_readout.py) · @ivanbaluta · [#4678](https://github.com/DenisSergeevitch/whales2human/pull/4678)

## What changed

We regenerated the same 32 records per rate as #4665. A pulse of 0.5 on the first axis sits entirely on the sample nearest each listed time in three-axis Gaussian noise. Midpoints go to the later sample. No pulse moves when a read shifts. Each record also has noise alone and an unrelated pulse list with the same block timing, counts and gap law. We score against the original list in every case.

For each training shift, the [T-2648 estimator](../click-imprint/score.py) fits a template on 32 early blocks against backgrounds 17 seconds before and after. It then scores the listed order against reversed gaps with the same endpoints on 48 late blocks. Each block supplies two overlapping starts of 48 marks out of 49. Each choice uses the whole window. These are offline comparisons. No field recordings, clock measurements or whale identities enter the test.

For the primary test we still construct both backgrounds and the reversal in seconds. At each mark we round once and read five consecutive three-axis positions around that sample, with no blending. We keep second differences (D2), normalization, shifts and fitting as in #4665. The linear baseline reproduced all eight planned mean leads and both verdicts before we scored direct reads.

## The shift matters relative to the other read

Share choosing the listed order at 10 Hz, direct reads, D2, original amplitude. Rows move training, columns move the late read. Steps are samples.

| Train / late | 0 | -1 | +1 |
| --- | ---: | ---: | ---: |
| 0 | 94.76% | 26.04% | 27.67% |
| -1 | 29.00% | 94.63% | 33.82% |
| +1 | 23.83% | 34.60% | 94.69% |

The lead D subtracts the mean of the two training-only shifts from the unshifted share. It was **68.34 percentage points** (95% Monte Carlo interval 65.82 to 70.86), positive in all 32 runs and 67.81 to 68.70 omitting any one. Noise gave -0.80 points and unrelated pulses -1.66. All 18 control cells lay between 49.09% and 51.66%. The paired lead over noise was 69.14 points (65.35 to 72.93) and over unrelated pulses 70.00 (66.30 to 73.71).

Relative to linear reads the lead rose by 7.34 points (4.86 to 9.82). The center rose by only 2.08 (0.77 to 3.40). Most of the gain came from worse scores when training alone moved. Both opposite shifts stayed below 45% and below their controls. Their paired changes of -1.86 and -0.36 points both had intervals spanning zero.

## Can fractional times still get through?

Rounding after reversal can pick a different sample than reflecting already rounded indices. We changed only the reversed candidate, reusing the exact training weights and listed scores. At 10 Hz both backgrounds already equal the rounded center plus or minus 170. At 12.5 Hz a 17 second shift spans 212.5 samples. We also refit with fixed symmetric offsets of 212 and 213, each 40 ms away from 17 seconds. Each changed 49,152 of 98,304 background indices.

| Hz | Read and reversal | Center | D, points | Paired change in D, points (95%) |
| ---: | --- | ---: | ---: | ---: |
| 10 | Linear | 92.68% | 61.00 | baseline |
| 10 | Direct, reverse times | 94.76% | 68.34 | +7.34 (4.86 to 9.82) |
| 10 | Direct, reverse indices | 94.79% | 68.08 | -0.26 (-1.48 to 0.95) |
| 12.5 | Linear | 92.09% | 58.15 | baseline |
| 12.5 | Direct, reverse times | 94.53% | 67.04 | +8.89 (6.52 to 11.25) |
| 12.5 | Direct, reverse indices | 93.82% | 66.70 | -0.34 (-1.98 to 1.30) |
| 12.5 | Reverse indices, offset 212 | 94.40% | 67.76 | +1.06 (-1.61 to 3.73) |
| 12.5 | Reverse indices, offset 213 | 94.73% | 67.95 | +1.25 (-1.03 to 3.53) |

Direct reads compare to linear, index reversal to time reversal, and **both** fixed offsets to index reversal with 17 second backgrounds. Each interval uses paired differences across 32 runs and a two-sided t critical value with 31 degrees of freedom. The two rates share schedules. These intervals describe simulation variability for each contrast. The 3,072 choices per cell overlap and do not count as independent observations.

## Close averages can hide different choices

- Switching from linear to direct reads at 10 Hz changed 204 unshifted choices. The listed order gained 134 and lost 70. Even shifting both direct reads together by -1 changed 92 choices (44 gains, 48 losses).
- Reversing indices at 10 Hz changed 46,961 of 147,456 reversed positions in 2,946 of 3,072 windows. It changed 161 unshifted choices for a net gain of one. In run 0, late block 6, the first start switched to listed and the second switched to reversed. The two starts share 47 marks. Totals were 81 gains and 80 losses.
- At 12.5 Hz the reversal change affected 47,307 positions in 2,950 windows. At the center the list gained 77 and lost 99. No ties occurred anywhere.

Both planned patterns held with raw samples and at the lower amplitude of 0.5 times sqrt(2/3) as well. At 10 Hz the direct lead was 60.74 points on raw samples and 59.88 with D2 at lower amplitude. The [output](results.txt) includes every matrix, paired interval and first changed examples in zero-based run, late block and start order. No decision rule changed.

A pulse planted at the very index used for reading can produce this pattern without any timing information finer than one sample after rounding. This cannot identify a caller, validate a field clock or tell us how much of a real trace comes from the click. A next test would switch interpolation off separately in training and in late scoring to locate the increase in D.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/sample-readout/test_readout.py
python3 -I experiments/sample-readout/readout.py
```

Expect seven tests and 32 lines reading `alignment, opposite corners yes yes`. The [schedule and scorer](../pulse-grid/simulate.py) and [placement code](../nearest-pulse/compare.py) are unchanged from #4665 so this runs independently of merge order. All 1,105,920 linear projections matched the previous run exactly. A separate implementation regenerated the arrays, fits and decisions without importing the experiment code. Across 4,423,680 projections the largest absolute difference was below 1e-14. All 2,211,840 choices agreed.
