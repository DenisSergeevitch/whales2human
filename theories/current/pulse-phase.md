# Position between samples predicted the direction of the weighting effect at 10 Hz

T-2648 · @ivanbaluta · [#4951](https://github.com/DenisSergeevitch/whales2human/pull/4951) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/dc2c748d35790b043e6d8bd9405b391fc43cd02f/experiments/pulse-phase/plan.md) · [Program](../../experiments/pulse-phase/phase.py) · [Tests](../../experiments/pulse-phase/test_phase.py) · [Full output](../../experiments/pulse-phase/results.txt)

**In all 32 fresh simulations at 10 Hz after second differences, the expected weight at the actual position gave a higher combined neighbor contribution than equal weights.** Shifting only the weight profile by half a sample put the contribution below the equal-weight baseline in all 32. The pulses, sampling times and trained templates stayed in place. The complete prediction did not hold across the three diagnostic settings.

## Why the position matters for a noise read

[In #4937](https://github.com/ivanbaluta/whales2human/blob/d2d1f35c73b355d8a60609fd6a13296365c9c41e/theories/current/pulse-weights.md) the local weight of each mark was the reciprocal length of its noise read. The difference from equal weighting appeared mainly with linear sampling. A mark a quarter of the way from one sample to the next gives those two samples weights of 0.75 and 0.25 during interpolation. At the midpoint they contribute equally. How much does that change the weight subsequently given to the entire read?

We calculated the expected reciprocal length of the 15 numbers in a noise read, using five positions on three axes. The input is independent standard normal noise. Both interpolation and second differences (D2) make adjacent positions correlated. We include those correlations. The table shows the expectation before matching the mean weight of each simulated record.

| Fraction of a sample interval | D2, linear | Raw, linear |
| --- | ---: | ---: |
| 0, on a sample | 0.11522 | 0.27207 |
| 0.125 | 0.14371 | 0.30824 |
| 0.25 | 0.18558 | 0.34641 |
| 0.375 | 0.24176 | 0.37884 |
| 0.5, midpoint | 0.27804 | 0.39232 |

The curve is symmetric around the midpoint. With D2 its midpoint weight is about 2.41 times its endpoint weight. With nearest sampling every position has the same expected weight. We checked the calculation against 262,144 independent noise segments at seven positions under each operator. The largest discrepancy was 1.14 standard errors or less.

## Four ways to weight the same projections

For each record, operator and late sampling method we kept the mean weight over all 4,608 mark occurrences. The **local** rule uses each mark's actual inverse noise length. **Equal** gives every mark their mean. **Phase** uses the expected weight at the listed fractional position, rescaled to that same mean. **Shifted** evaluates the curve half an interval away, wrapping around, and again matches the mean. Only the relative weights of the phase and shifted rules are independent of the particular noise draw.

Each artificial pulse splits across two adjacent samples. When pulse starts are three samples apart, their signals can overlap after D2. Group O contains both ends of those pairs and B contains the remaining marks. Placement F leaves amplitudes in their original order at O and swaps them at B. G relocates those runs of unchanged marks while retaining their lengths and order.

We measure how the projection at each listed mark onto a fixed early [T-2648 template](../../experiments/click-imprint/score.py) changes from G to F. The contrast is the mean change per O occurrence minus that per B occurrence. The combined contribution H is the contrast with all neighbors minus the contrast with only the focal pulse. Earlier and later contributions average each side's addition over both orders of restoration. The four versions of each mark share the same multiplier within a rule.

## Fresh records 224-255 at 10 Hz D2

| Weighting | H in projection units per mark | 95% interval |
| --- | ---: | ---: |
| Local noise | +0.28257 | +0.25498 to +0.31017 |
| Equal | +0.26496 | +0.23857 to +0.29135 |
| Expected at listed position | +0.28428 | +0.25583 to +0.31272 |
| Expected half a sample away | +0.24494 | +0.22052 to +0.26936 |

The plan required positive lower bounds for the first three paired differences below, both on the listed schedule and after subtracting the result on an unrelated pulse train. The unrelated signal was read at the listed times with the same labels and weights. All six lower bounds were positive.

| Difference in H | Listed (95% interval) | After control (95% interval) |
| --- | ---: | ---: |
| Local minus equal | +0.01761 (+0.01352 to +0.02171) | +0.01772 (+0.01312 to +0.02231) |
| Phase minus equal | +0.01932 (+0.01655 to +0.02209) | +0.01922 (+0.01632 to +0.02213) |
| Phase minus shifted | +0.03934 (+0.03381 to +0.04487) | +0.03904 (+0.03330 to +0.04478) |
| Shifted minus equal | -0.02002 (-0.02279 to -0.01725) | -0.01981 (-0.02265 to -0.01697) |

Both sides contributed to the phase minus equal difference. Earlier pulses added +0.01061 and later pulses +0.00871. The within-group association between the expected weight and the unweighted contribution accounted for +0.01960. The part from differences in group mean weights was -0.00028 (-0.00097 to +0.00041). Counting each mark once and recomputing the means gave +0.01924 for phase minus equal and +0.03918 for phase minus shifted.

With linear late reads the phase minus equal differences were +0.03935 and +0.03792 for linear and nearest training respectively. Both nearest late comparisons were exactly zero by design. A next test could apply the linear weight curve to the nearest late reads, preserving their own mean. This would test whether the same dependence on position remains in the projection when the late read itself uses no interpolation.

## Counterexamples and limits

- Run 234 had a negative local minus equal difference (-0.00169) even though phase minus equal was positive (+0.01666). Local weights raised H in 31 of 32 records. The phase minus equal difference ranged from +0.00640 in run 241 to +0.03737 in run 231. Leaving out one record at a time gave mean differences of +0.01874 to +0.01973.
- Local minus phase was -0.00170 (-0.00503 to +0.00163). Conditional on the schedules, placements and early fits, the clean F minus G projection is independent of late noise. The expected record mean weight equals the mean of the position profile before rescaling. Thus the local minus phase difference has zero expectation by construction. Its interval checks consistency and cannot establish equivalence.
- The ordinary full-signal F minus G accuracy change was +1.18383 percentage points. Only the ordinary pipeline chose between the listed and reversed rhythms. Weighting individual projections here provides no evidence of improved accuracy or whale behavior.

| Fresh diagnostic | Local minus equal H | Phase minus equal H | Phase minus shifted H |
| --- | ---: | ---: | ---: |
| 10 Hz raw | +0.00059 | +0.00038 | +0.00074 |
| 12.5 Hz D2 | +0.01480 | +0.01123 | +0.02552 |
| 12.5 Hz raw | -0.00042 | -0.00045 | -0.00089 |

On raw samples all three directions were unresolved at both rates. At 12.5 Hz D2, H was negative with all four rules. Phase minus equal was positive before control (+0.00102 to +0.02144), but the adjusted interval included zero (-0.00030 to +0.02116). Phase minus shifted passed both comparisons. The rate changes group membership. O covered 28,268 of 147,456 occurrences at 10 Hz and 1,450 at 12.5 Hz. We retained 22 and 2,434 windows without O respectively.

Runs 192-223 reproduced the 16 targets from #4937. In that exploratory batch the 10 Hz D2 differences were +0.01550 for local minus equal, +0.01634 for phase minus equal and +0.03341 for phase minus shifted. The prediction also passed at 12.5 Hz D2 in that batch. The fresh records did not confirm it there.

Each individual two-sided 95% Monte Carlo t interval uses 32 independent simulated records per batch. Within a record we pooled occurrences over 48 late blocks with two 48-mark windows sharing 47 marks. We averaged across 16 placements, two early templates and four methods. Rates share schedules. We did not pool rates or batches or adjust for multiplicity. No records were excluded. All ordinary controls passed with no ties. The verdict uses only the three planned comparisons. We narrowed the code's missing-data check to those comparisons and verified identical results for all eight batch and setting combinations. No scoring or decision rules changed.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-phase/test_phase.py
python3 -I experiments/pulse-phase/phase.py
```

Expect eight tests. Under `Hz 10 D2 first 224` look for `phase-equal H 0.0193182 0.0165478 0.0220886`, `phase-shifted H 0.0393378 0.0338091 0.0448665` and `position prediction supported`. I denotes raw samples. L and N in method pairs denote linear and nearest, training first. Eleven helper programs are unchanged from #4937.

The program integrates over the noise distribution using the covariance of the five positions. An independent implementation used filter autocorrelation, a different change of variable for the integral and separate noisy reads. It regenerated both batches without importing the experiment programs. Across 2,466,250,752 paired terms for the four pulse subsets and four weighting rules, the largest absolute discrepancy was below 1.3e-13. Per-record contrasts agreed within 5e-15. All ordinary unshifted choices matched, as did vote totals and tie counts across the nine shifts.
