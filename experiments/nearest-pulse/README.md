# A whole pulse at the nearest sample is enough

T-2648 · @ivanbaluta · [#4665](https://github.com/DenisSergeevitch/whales2human/pull/4665) · synthetic check

**Both features of [#4653](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/README.md) survived.** When training and test moved together, the preference for the listed rhythm returned to its original level. Moving them in opposite directions still favored the reversal. Putting each pulse on just one sample made the first contrast larger and the second less extreme.

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/0cf5dfb46c134291fc2cfe1c1c14de5bf8ae0ce4/experiments/nearest-pulse/plan.md) · [Comparison](compare.py) · [Tests](test_compare.py) · [Full output](results.txt) · [Replay](#replay)

## What changed

We regenerated the 32 artificial records from #4653, using the same times and three-axis noise. Each run trains on 32 blocks of 48 marks and tests on 48 later blocks of 49. Each late block gives two choices, marks 1-48 and 2-49. For each start, the listed gap order competes with its own reversal. The higher projection wins, with half credit for a tie.

- **Split** places a total pulse of 0.5 across the two bracketing samples in proportion to the fractional time, as in [#4268](../matched-search-rhythm/plan.md).
- **Nearest** places all 0.5 at the closest sample. Exact midpoints go to the later sample following [#4282](../within-sample/score.py). That study used field times and different alternatives.
- **Lower** also uses the closest sample, with a fixed amplitude of 0.408248. This matches the expected raw energy of the split pulse for a uniform fractional position.

Only planting changed. The [estimator](../click-imprint/score.py) still reads the original fractional times, including reversed alternatives and the two training backgrounds 17 seconds away. Each placement has its own fits and unrelated pulse control. Noise is shared. We used no field recordings or measured click times.

## Move training and test separately

Percent choosing the listed order for nearest at 10 Hz with the usual second differences (D2). One step is 100 ms. Training moves down the rows and test placement changes across columns.

| Training | Earlier test | Original test | Later test |
| --- | ---: | ---: | ---: |
| Earlier | **92.87** | 32.75 | 35.68 |
| Original | 31.67 | **92.68** | 32.13 |
| Later | 34.96 | 30.60 | **93.03** |

The center beat the mean of the two training-only shifts by **61.00 percentage points** (D). All 32 runs had a positive D. Omitting any one run left 60.55 to 61.61 points. Each shifted diagonal beat moving only one side and stayed within five points of the center.

The opposite corners were below 45% and below both controls. They rose from 31.22% and 29.72% with split pulses to 35.68% and 34.96%. The paired increases were 4.46 points (95% interval 2.78 to 6.14) and 5.24 (3.82 to 6.66). Thus the preference for the reversal at opposite placements became **weaker**.

| 10 Hz, D2 | Center % | D (pp) | 95% Monte Carlo interval for D |
| --- | ---: | ---: | ---: |
| Noise alone | 49.48 | -1.03 | -4.34 to +2.29 |
| Nearest pulses on an unrelated schedule | 48.47 | -2.12 | -5.10 to +0.87 |
| Split at listed times | 87.04 | +45.85 | +42.62 to +49.07 |
| Nearest at listed times | 92.68 | +61.00 | +58.14 to +63.86 |
| Lower at listed times | 87.92 | +53.17 | +50.17 to +56.17 |

The nearest D exceeded noise D by 62.03 points (57.47 to 66.59) and unrelated D by 63.12 (58.84 to 67.40). Every control cell was within five points of 50% and every control D was below five points in absolute value. Both [planned checks](plan.md#decisions-before-scoring) passed separately.

## Does extra pulse energy explain the difference?

The same total of 0.5 usually makes a higher peak on one sample. Over the listed 10 Hz pulses, mean peak rose from 0.37487 to 0.5 and mean energy from 0.16662 to 0.25 before noise. Lowering the nearest amplitude gave energy 0.16667. At 12.5 Hz the split energy was 0.16673. [All measured means](results.txt) include the unrelated schedules too.

At 10 Hz on D2 the reduced amplitude took 7.83 points off the nearest D (95% interval for the decrease 6.96 to 8.70). It still led split by 7.32 points (6.15 to 8.50). Both predictions held at this lower level. Similar raw energy leaves a difference in peak, waveform and filtered energy.

Here are the paired contrasts across runs. I reads centered raw samples without second differences. The 12.5 Hz step is 80 ms. Both predictions also passed with I and at 12.5 Hz.

| Rate and operator | Split D | Nearest D | Lower D | Nearest minus split D, 95% interval (pp) |
| --- | ---: | ---: | ---: | ---: |
| 10 Hz D2 | 45.85 | 61.00 | 53.17 | +15.15 (13.51 to 16.79) |
| 10 Hz I | 39.89 | 53.40 | 46.78 | +13.51 (11.82 to 15.20) |
| 12.5 Hz D2 | 41.98 | 58.15 | 50.26 | +16.18 (14.77 to 17.59) |
| 12.5 Hz I | 34.28 | 47.04 | 41.80 | +12.76 (11.61 to 13.91) |

Intervals are paired t intervals over 32 separate fits for each difference. The 96 choices in a run share training and the two rates reuse schedules. These are estimates of simulation variability only.

## Where choices disagreed

At the center, nearest beat split by 5.63 points (4.59 to 6.67) at 10 Hz on D2. Of 3,072 choices, 179 moved to the listed order and six moved to the reversal. The first gain was (0, 7, 0) and the first loss (6, 39, 1). Indices give the zero-based run, late block and start. Late block 0 is schedule row 32. Moving both halves earlier within nearest changed 156 choices (81 gains and 75 losses). Moving both later changed 171 (91 and 80). No scores tied.

The result rules out a requirement for **splitting the planted pulse** in this model. The nearest index still depends on which half of the interval contains the mark. The scorer still interpolates. The effect cannot identify the origin of a field trace, validate a clock or demonstrate a listener response. The [recorded result](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/README.md) was much smaller.

Next, keep nearest planting fixed and vary how the scorer reads the trace. Compare interpolated reads with the closest sample for listed, reversed and background times. This would test whether the fractional information at readout is needed.

## Replay

From the repository root, use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No data files or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/nearest-pulse/test_compare.py
python3 -I experiments/nearest-pulse/compare.py
```

Expect six tests, `#4653 split checked at both rates` and eight lines reading `alignment, opposite corners yes yes`. The program checks the four baseline D values and verdicts before the new placements. Run `python3 -I experiments/pulse-grid/simulate.py` for the [original output](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/results.txt). All 104 lines matched, ignoring line endings. The [parent program](../pulse-grid/simulate.py) is unchanged. The program prints matrices in order 0, -1, +1 on both axes. Each interval gives the mean, lower and upper bounds.

A separate implementation regenerated all three placements without importing the project scorers. Across 1,548,288 projections the largest absolute difference was below 1e-14. All 774,144 decisions and reported summaries agreed. No thresholds, amplitudes or exclusions changed after scoring.
