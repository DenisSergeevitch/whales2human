# A neighboring pulse helped, but missed the five-point target

T-2648 · @ivanbaluta · [#4980](https://github.com/DenisSergeevitch/whales2human/pull/4980) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/e3fc6491631f2ef199c409a732a9c2da7a773bc9/experiments/neighbor-recovery/plan.md) · [Program](../../experiments/neighbor-recovery/recovery.py) · [Tests](../../experiments/neighbor-recovery/test_recovery.py) · [Full output](../../experiments/neighbor-recovery/results.txt)

**With training moved five samples, restoring the adjacent pulse raised the share of listed rhythms selected from 51.69% to 55.44%.** The gain at 10 Hz after second differences was +3.74 percentage points (pp), below the planned five. Its 95% interval (+1.92 to +5.57) includes five. The primary prediction failed on the observed mean. A gain of that size remains possible.

## Why reaching five samples matters

In [a recount of #4652](https://github.com/DenisSergeevitch/whales2human/pull/4652#pullrequestreview-6544802653), @YevgeniyMovsesov found that moving training by two samples made the recorded rhythm lose to its reversal more often. Five samples away, it won more often again. Could the fit be picking up a neighboring click? Or does the score rise simply because the focal pulse stops hurting the fit?

We tested this question on artificial pulses from [#4653](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/README.md). Each pulse splits over raw samples i and i+1. At shift +5 the five interpolated second differences use raw samples i+2 through i+9. At -5 they use i-8 through i-1. Neither range contains the focal pulse. Either can reach a second neighbor.

For each early read we removed only the immediately preceding pulse at negative shifts or the immediately following pulse at positive shifts. At a block edge with no such pulse we kept the read unchanged. We restored the original noise at the two affected samples before filtering and normalization. We refit [the T-2648 template](../../experiments/click-imprint/score.py) each time. The background reads 17 s to either side and all later decisions kept the full signal and the same times within each comparison. The earlier [#4914](https://github.com/DenisSergeevitch/whales2human/pull/4914) and [#4929](https://github.com/DenisSergeevitch/whales2human/pull/4929) interventions instead changed late reads.

## What recovered at 10 Hz after second differences?

On 32 new records the aligned fit won 2,716 of 3,072 choices (88.41%). For each nonzero displacement we averaged both directions. Each row below has 6,144 choices per column (32 records, two signs, 48 late blocks and two starts). Each choice compares the listed rhythm with the same 48 marks in reversed gap order. All 32 early blocks supplied 48 reads each. No ties, exclusions or abstentions.

| Pulses available to each early central read | Two samples | Five samples | Rise in pp (95% interval) |
| --- | ---: | ---: | ---: |
| Full train | 1,763 (28.69%) | 3,406 (55.44%) | +26.74 (+22.48 to +31.00) |
| Drop the adjacent pulse | 2,041 (33.22%) | 3,176 (51.69%) | +18.47 (+13.56 to +23.39) |
| Focal and adjacent only | 1,763 (28.69%) | 3,498 (56.93%) | +28.24 (+24.05 to +32.43) |
| Focal only | 2,041 (33.22%) | 3,268 (53.19%) | +19.97 (+15.12 to +24.82) |
| Noise throughout | 2,989 (48.65%) | 3,112 (50.65%) | +2.00 (-0.32 to +4.33) |
| Unrelated rhythm throughout | 3,004 (48.89%) | 3,151 (51.29%) | +2.39 (+0.07 to +4.71) |

Restoring the neighbor **hurt** at two samples (-4.52 pp) and **helped** at five (+3.74 pp). Even with only the focal pulse allowed, the score rose nearly 20 points. At five that central read contains pure noise. Its background and late reads still contain pulses, so it differs from noise throughout. A rise alone cannot establish that the fit recovered the adjacent pulse.

At five, the full train beat noise by +4.79 pp (+1.40 to +8.17) and the unrelated rhythm by +4.15 (+0.72 to +7.59). Both controls were within five points of 50%. The adjacent gain was +4.13 pp at -5 and +3.35 at +5. All primary requirements except the size of the mean adjacent gain passed.

## Counterexamples and sensitivity

Restoration switched 504 losses to wins and 274 wins to losses. The other 5,366 decisions stayed fixed. Run 352 at -5 had both a gain (schedule row 57, start 1) and a loss (row 43, start 2). Rows count from zero, starts from one. The gain was positive in 23 records, zero in one and negative in eight. In run 371 it cut the count from 106 to 99 of 192. Omitting any one run left +3.26 to +3.98 pp.

| Rate and processing | Full at five | Drop at five | Full minus Drop in pp (95% interval) | Planned rule |
| --- | ---: | ---: | ---: | --- |
| 10 Hz, second differences (primary) | 55.44% | 51.69% | +3.74 (+1.92 to +5.57) | Failed |
| 10 Hz, raw | 61.65% | 47.12% | +14.53 (+9.90 to +19.17) | Passed |
| 12.5 Hz, second differences | 60.47% | 51.81% | +8.66 (+7.13 to +10.19) | Passed |
| 12.5 Hz, raw | 65.06% | 43.57% | +21.48 (+18.43 to +24.54) | Passed |

Intervals are individual paired 95% Monte Carlo t intervals across records, with 31 degrees of freedom. Signs, overlapping windows, processing choices and rates are repeated views. None of the three diagnostic passes reverses the primary verdict.

Five samples cover 500 ms at 10 Hz and 400 ms at 12.5 Hz. The available gaps span 300 to 800 ms. A useful next test would hold displacement at 400 ms (four versus five samples) and check which raw supports actually enter each read. These simulations do not resolve the cause of the [recorded result](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/README.md), verify a clock or identify a caller or listener.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No data downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/neighbor-recovery/test_recovery.py
python3 -I experiments/neighbor-recovery/recovery.py
```

Expect six tests. The unchanged [#4653 generator](../../experiments/pulse-grid/simulate.py) reproduced the four aligned percentages on runs 0-31. On runs 352-383 look for `Full minus Drop 5 [3.74349 1.91576 5.57122]` and `decision unsupported` in the first block.

A second implementation regenerated signals, tracked the source pulse at each raw index and solved the fits by Cholesky decomposition. All 331,776 new choices matched, including both controls and zero shift. After scoring we printed the counts and worst run and summed sign counts before division. Rerunning changed one displayed diagnostic at the fifth decimal (12.5 Hz, second differences, +5). All decisions and contrasts stayed the same.
