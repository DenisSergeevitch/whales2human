# A fixed artificial pulse can reproduce the alignment pattern

T-2648 · @ivanbaluta · [#4653](https://github.com/DenisSergeevitch/whales2human/pull/4653) · synthetic check

**A small pulse at every listed time was enough.** At 10 Hz the original estimator preferred the listed rhythm over its reversal 87.04% of the time. Training one sample earlier or later cut this to 42.84% or 39.55%. Moving the late samples along with training brought it back to 87.01% or 87.50%. Noise alone and pulses on a different schedule stayed close to 50%.

The shape resembles [#4652 on recorded acceleration](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/README.md). The size differs sharply. The advantage over the mean of the two training shifts was **45.85 percentage points here versus 11.94 in the field**. The simulation fixes the amplitude independently of those field scores. It cannot tell us how much of the recorded effect came from an instrument or an animal.

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/9910bb848435876215b395fadfb7826500a15698/experiments/pulse-grid/plan.md) · [Program](simulate.py) · [Tests](test_simulate.py) · [All twelve grids and contrary choices](results.txt) · [Replay](#replay)

## What the test saw

Every click time and sensor sample was generated. There are no recordings or simulated animal responses. In each of 32 runs we trained on 32 early blocks of 48 marks and tested on 48 later blocks of 49. The gaps were independent draws between 0.3 and 0.8 seconds. For each late block we compared the first 48 and then the last 48 marks with their own reversed gaps. The endpoints stay fixed. Higher projection wins, a tie earns half a point. We averaged both starts within a run before comparing runs.

On the same three-axis Gaussian noise we either planted no pulse, planted a pulse at every mark, or planted the same number of pulses at independently drawn times in the same blocks. Each pulse adds 0.5 to the first axis, split between the two bracketing samples as in [#4268](../matched-search-rhythm/plan.md). We always gave the learner the original list, including when the pulses followed the unrelated schedule. The pulses stayed put when the learner or test moved.

We used [the T-2648 projection](../click-imprint/score.py). It reads five adjacent positions, normalizes each click vector and learns weights from the early blocks against background views 17 seconds either side. Moving one sample preserves four of the five positions. Training and test each had three placements. The following percentages use the usual second difference (D2). Rows move training and columns move the test. The earlier and later steps are 100 ms at 10 Hz.

| 10 Hz with pulses at listed times | Earlier test | Original test | Later test |
| --- | ---: | ---: | ---: |
| Earlier training | **87.01** | 42.84 | 31.22 |
| Original training | 42.09 | **87.04** | 43.07 |
| Later training | 29.72 | 39.55 | **87.50** |

Both planned predictions passed. Each moved diagonal beat shifting just one side and was within five points of the center. With opposite shifts both corners fell below 45% and below each control. In the recorded comparison the corresponding corners were 39.54% and 39.14%. Here a model with a fixed planted pulse can even favor the reversal when the two halves disagree by two samples.

## What the controls rule out

D is the center minus the average of the two training-only shifts, in percentage points. The 95% intervals use the variability of 32 independent fits and test sets. Each fit contributes 96 correlated decisions. All nine cells of every control grid stayed within five points of 50%. No control had an absolute D of five points or more.

| 10 Hz, D2 | Center % | D (pp) | 95% Monte Carlo interval | Positive runs | D omitting one run |
| --- | ---: | ---: | ---: | ---: | ---: |
| Noise | 49.48 | -1.03 | -4.34 to +2.29 | 12/32 | -1.55 to -0.35 |
| Listed pulses | 87.04 | +45.85 | +42.62 to +49.07 | 32/32 | +45.33 to +46.44 |
| Unrelated pulses | 48.86 | -1.53 | -4.51 to +1.45 | 12/32 | -2.05 to -0.94 |

Within runs, the listed pulse advantage D exceeded noise D by 46.88 pp (95% interval 42.13 to 51.62) and unrelated pulse D by 47.38 pp (42.86 to 51.90). These are separate estimates of simulation variability under the stated generator. They say nothing about uncertainty across whales.

## Is taking the second difference essential?

We refitted the entire estimator on the same samples with just one change. The comparison I reads the centered raw sample instead of the second difference. Interpolation, normalization, background subtraction and learned weights remain part of the procedure. The two rates use the same schedules with separate noise.

| Listed pulses | Center % | D (pp) | 95% interval for D | Earlier / later matched % | Opposite corners % |
| --- | ---: | ---: | ---: | ---: | ---: |
| 10 Hz, D2 | 87.04 | +45.85 | 42.62 to 49.07 | 87.01 / 87.50 | 31.22 / 29.72 |
| 10 Hz, I | 89.52 | +39.89 | 36.87 to 42.92 | 89.91 / 88.64 | 33.76 / 32.65 |
| 12.5 Hz, D2 | 86.72 | +41.98 | 39.52 to 44.43 | 87.27 / 87.60 | 32.45 / 30.73 |
| 12.5 Hz, I | 89.94 | +34.28 | 32.06 to 36.50 | 90.07 / 90.36 | 36.30 / 37.04 |

Both predictions passed in every row, including at 80 ms per sample. D2 increased D by 5.96 pp at 10 Hz (paired 95% interval 3.17 to 8.74) and 7.70 pp at 12.5 Hz (5.18 to 10.21). The second difference amplifies this contrast but is unnecessary for either feature in this setup.

## Which choices changed?

At 10 Hz with D2 and listed pulses, moving both sides earlier changed 187 of 3,072 decisions (6.09%, 93 gains and 94 losses). Moving both later changed 222 (7.23%, 118 gains and 104 losses). The first loss for the earlier placement was run 0, late block 6, start 0. The first gain was run 0, late block 38, start 0. For later placement the first loss was (0, 13, 1) and gain (0, 41, 0). These are zero-based indices, with late block 0 at schedule row 32 and start 1 dropping the first mark.

The [full output](results.txt) includes all controls, omission ranges, paired differences and first examples. No individual projection comparison tied. During independent verification we found that dividing each count by 96 before subtraction miscounted four exact zero run leads as positive. We now subtract counts first. With I the positive counts changed from 16 to 14 for 10 Hz noise, 17 to 16 for 10 Hz unrelated pulses and 20 to 19 for 12.5 Hz unrelated pulses. No votes or verdicts changed. We kept all runs and the original parameters.

## Limits and next test

The [earlier impulse example](../click-imprint/README.md) showed how a common shift could preserve a projection. This test uses irregular rhythms and checks both alternatives. It requires an input linked to the marks in this comparison. The experiment does not show that the algorithm invents the field association out of noise, or that a real trace is an instrument artifact. It cannot identify who clicked or what another whale heard. No discovery or progress change.

One remaining distinction is how the pulse lands between samples. Repeat with the same amplitude and the same random draws while depositing each pulse entirely on the nearest sample, as in the [placement comparison in #4282](../within-sample/plan.md). Test both opposite corners again. That would separate linear pulse placement from the interpolation still used to read the trace.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No data files, downloads or manual labels are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-grid/test_simulate.py
python3 -I experiments/pulse-grid/simulate.py
```

Expect seven tests and four lines reading `alignment, opposite corners yes yes`. Output matrices use order 0, -1, +1 on both axes. The table above puts zero in the middle. Each interval line gives the mean, lower and upper bounds. A second local program regenerated the inputs and computed the interpolation, covariance, fits and choices without importing the project scorers. All 331,776 decisions agreed. The largest absolute difference across 663,552 projections was below 1e-14.
