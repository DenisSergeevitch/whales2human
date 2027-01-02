# Both neighbor contributions survived a shared noise scale at 10 Hz

T-2648 · @ivanbaluta · [#4931](https://github.com/DenisSergeevitch/whales2human/pull/4931) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/9d160b36cdb5109769994d5de7faccdacc55da80/experiments/pulse-scale/plan.md) · [Program](../../experiments/pulse-scale/scale.py) · [Tests](../../experiments/pulse-scale/test_scale.py) · [Full output](../../experiments/pulse-scale/results.txt)

**Adding neighbors still raised the contrast per mark when the pulses could no longer change the denominator.** On 32 fresh synthetic records at 10 Hz after second differences, fixing the scale increased the combined effect from +0.24605 to +0.26966 projection units per mark. The change went the other way at 12.5 Hz. The result concerns an offline score in this simulator.

## What was held fixed?

In [#4929](https://github.com/ivanbaluta/whales2human/blob/d82be443fea4fbf643ea7a6e2ae58630e410df3a/theories/current/pulse-sides.md) each late read was divided by its own length. Returning a neighbor changed both the signal in the numerator and its length in the denominator. Here we also divide by the length of the **noise alone** at that mark, after the same filter and sampling. That length is shared across pulse subsets and placements. It still varies across marks, filters and sampling methods. The ordinary [T-2648 templates](../../experiments/click-imprint/score.py) fitted on complete early records stay fixed.

Each synthetic pulse occupies two samples. Pulses starting three samples apart can share a sample after second differences (D2). We label both ends of those pairs O and every other mark B on the complete block of 49. Placement F leaves amplitudes in their original order at O and swaps them at B. G relocates those runs of unchanged marks while preserving their lengths and order.

For each listed late mark we measure how its projection onto the early template changes from G to F. The contrast is the average change per O occurrence minus that per B occurrence. We retain the focal pulse and the same noise in four versions of each read. These are the means on runs 160-191 at 10 Hz D2.

| Retained pulses | Ordinary O | Ordinary B | O minus B | Fixed O | Fixed B | O minus B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S, focal alone | -0.06487 | +0.01563 | -0.08050 | -0.11074 | +0.02627 | -0.13701 |
| P, focal and earlier | +0.07071 | +0.01689 | +0.05382 | +0.03755 | +0.02777 | +0.00978 |
| N, focal and later | +0.04774 | +0.01646 | +0.03128 | +0.01315 | +0.02728 | -0.01413 |
| C, complete | +0.18326 | +0.01772 | +0.16555 | +0.16143 | +0.02878 | +0.13265 |

The full contrast C fell on the fixed scale, but the isolated contrast S fell further. This is how the contribution from neighbors H = C-S increased. The fixed C interval itself included zero (-0.00700 to +0.27230).

## Paired effects on fresh records

We average an addition made first and the same addition made second. Earlier pulses contribute E = ((P-S)+(C-N))/2. Later pulses contribute L = ((N-S)+(C-P))/2. Their sum is H. Changes are computed within each record before constructing intervals.

| Contribution | Ordinary (95% interval) | Fixed (95% interval) | Fixed minus ordinary (95% interval) |
| --- | ---: | ---: | ---: |
| Earlier | +0.13429 (+0.11561 to +0.15298) | +0.14679 (+0.12633 to +0.16724) | +0.01249 (+0.00998 to +0.01501) |
| Later | +0.11176 (+0.09135 to +0.13216) | +0.12287 (+0.10069 to +0.14505) | +0.01112 (+0.00865 to +0.01359) |
| Combined | +0.24605 (+0.21985 to +0.27225) | +0.26966 (+0.24137 to +0.29795) | +0.02361 (+0.02039 to +0.02683) |

We also planted an unrelated rhythm and split it by ordinal, still reading at the listed times. Subtracting this control gave the following paired estimates.

| Contribution | Ordinary net | Fixed net | Change in net (95% interval) |
| --- | ---: | ---: | ---: |
| Earlier | +0.13509 | +0.14865 | +0.01356 (+0.01066 to +0.01646) |
| Later | +0.11090 | +0.12276 | +0.01186 (+0.00881 to +0.01490) |
| Combined | +0.24599 | +0.27140 | +0.02541 (+0.02122 to +0.02961) |

All six net levels had positive lower bounds, as did their listed counterparts. Both contributions survived. On the fixed scale E was +0.14829 in O and +0.00150 in B. L was +0.12389 in O and +0.00101 in B. Both means stayed positive for both early placements and all four training and test methods. Counting every mark once gave E = +0.14635 and L = +0.12265.

The ranking switched between batches. In the replay of runs 128-159 the ordinary E and L were +0.10380 and +0.13966, rising to +0.11466 and +0.15297. Earlier pulses had the larger mean on fresh records. Neither fresh E-L interval excluded zero, on the ordinary scale (-0.00652 to +0.05159) or the fixed scale (-0.00802 to +0.05585).

## Where the prediction has limits

- E was positive in 32 of 32 records and L in 31 of 32 on both scales. In run 190 L was -0.00386 with ordinary normalization and -0.00074 with the fixed denominator. Fixing the scale increased E in all records and L in 30. L decreased in runs 167 and 178.
- H increased in all 32 records. Leaving out one record at a time gave mean increases from +0.02310 to +0.02416. Individual marks can go the other way. At run 160, early F, linear training and test, draw 0, block 0, mark 17 (zero-based), only earlier pulses reached the read. Their contribution changed from +0.03905 to -0.05295.
- On the ordinary scale the second addition was slightly smaller, J = (C-N)-(P-S) = -0.0000629 (-0.0001123 to -0.0000135). With the same denominator the numerator is linear and J vanishes by construction. The maximum absolute residual at any term across all settings was below 2e-15 in the replay program. This checks the arithmetic. The directions of E and L still depend on the data.

| Fresh setting | Ordinary H | Fixed H | Paired change (95% interval) | Change after control |
| --- | ---: | ---: | ---: | ---: |
| 10 Hz D2 | +0.24605 | +0.26966 | +0.02361 (+0.02039 to +0.02683) | +0.02541 |
| 10 Hz raw | +0.01594 | +0.01153 | -0.00442 (-0.00703 to -0.00181) | -0.00473 |
| 12.5 Hz D2 | -0.03227 | -0.05923 | -0.02696 (-0.03387 to -0.02006) | -0.02648 |
| 12.5 Hz raw | +0.00339 | +0.00281 | -0.00057 (-0.00185 to +0.00071) | +0.00073 |

The decreases at 10 Hz raw and 12.5 Hz D2 also passed the control comparison. At 12.5 Hz D2 both H intervals included zero despite the resolved paired decrease. None of the three diagnostic settings established positive contributions from both sides. Changing rate also changes the pairs. At 10 Hz O covered 27,872 of 147,456 occurrences and at 12.5 Hz it covered 1,397. We retained all windows, including 22 and 2,432 respectively without O.

Each two-sided 95% Monte Carlo t interval uses 32 independent simulated records per batch. Within a record the two 48-mark windows from each of 48 late blocks share 47 marks. We pooled occurrences by group and averaged across 16 placements, four sampling methods and two early placements. Rates share schedules. Intervals are individual, without multiplicity adjustment. No records were excluded or decision rules changed.

Only the ordinary pipeline made choices between rhythms and their reversals. Its late F minus G accuracy change at 10 Hz D2 was +1.08693 percentage points (+0.89319 to +1.28068). All noise and unrelated checks passed on all nine shifts with no ties. The fixed-scale increase in H does not imply improved accuracy or an effect in whales. The clean noise vector is available here because we generated it.

A next test could use one denominator across all marks of a simulated record for each operator and late method. Comparing that with the local noise scale would separate the effect of weighting individual marks by the inverse length of their noise read.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-scale/test_scale.py
python3 -I experiments/pulse-scale/scale.py
```

Expect seven tests and all 16 targets from #4929. Under `Hz 10 D2 first 160` look for `fixed H 0.2696598 0.2413655 0.2979541`, `change H 0.0236105 0.0203899 0.0268312` and `both contributions persist supported`. I denotes raw samples. L and N in method pairs denote linear and nearest, training first. Nine helper programs are unchanged from #4929.

On the fixed scale noise cancels in the numerator. The program reads the clean F minus G pulses and divides by the length of the three-axis noise read. It checks whole noisy records at three positions in run 128. A separate implementation regenerated both batches without importing the experiment programs, scaled the two noisy reads separately and checked the flanks from the pulse orientations. Across 1,233,125,376 paired term changes the maximum absolute discrepancy was below 3e-14. Per-record contrasts, unshifted decisions, vote totals and tie counts across the nine shifts were checked independently.
