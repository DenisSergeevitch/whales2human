# Both neighbor contributions survived equal weights across marks

T-2648 · @ivanbaluta · [#4937](https://github.com/DenisSergeevitch/whales2human/pull/4937) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/90c67cfc0212f8d0af9d9286e0ece063c8cdddf2/experiments/pulse-weights/plan.md) · [Program](../../experiments/pulse-weights/weights.py) · [Tests](../../experiments/pulse-weights/test_weights.py) · [Full output](../../experiments/pulse-weights/results.txt)

**Equalizing the weights reduced the combined contribution from +0.26504 to +0.24954 projection units per mark.** Earlier and later pulses each retained a positive mean contribution on 32 fresh simulations at 10 Hz after second differences. Local weights raised the combined contrast in all 32 records. The increase was associated with which marks received more weight within each group.

## What changes when every mark gets the same weight?

In [#4931](https://github.com/ivanbaluta/whales2human/blob/b183974e289a89e9875575edc3e42e0dcb52b799/theories/current/pulse-scale.md) the denominator at a mark was the length d of a 15-component noise vector after filtering and sampling. Restoring a pulse could no longer change d. But one mark could still receive more weight than another because each projection was multiplied by 1/d.

Here we compare three ways of weighting those same projections. All keep the ordinary [T-2648 templates](../../experiments/click-imprint/score.py), noise, mark times and pulse orientations unchanged.

- **Local** uses 1/d at the listed mark as in #4931.
- **Equal** gives every mark the mean of 1/d over all 4,608 late occurrences in a record. We compute this separately by rate, filter and late sampling method. For 10 Hz after second differences (D2) these means averaged 0.19238 for linear sampling and 0.11527 for nearest sampling.
- **Group** gives each mark the mean of 1/d within its group. This intermediate calculation separates differences between group means from variation within groups.

Each pulse splits across two adjacent samples. When pulse starts are three samples apart, their filtered signals can overlap. Group O contains both ends of all such pairs and B contains the other marks. Placement F leaves amplitudes in their original order at O and swaps them at B. G relocates those runs of unchanged marks while retaining their lengths and order.

At a listed late mark we measure the projection change from G to F against the same early template. The contrast is the mean change per O occurrence minus that per B occurrence. For each focal mark we restore earlier and later neighbors in both orders. Their average additions are E and L. Their sum H is the contrast with all pulses minus the contrast with only the focal pulse. The weights stay the same across these four reads and both placements.

## Primary comparison on runs 192-223

| Contribution at 10 Hz D2 | Local | Equal | Local minus equal (95% interval) | Difference after control (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| Earlier (E) | +0.14004 | +0.13107 | +0.00897 (+0.00679 to +0.01115) | +0.00898 (+0.00609 to +0.01186) |
| Later (L) | +0.12500 | +0.11846 | +0.00653 (+0.00467 to +0.00839) | +0.00603 (+0.00352 to +0.00855) |
| Combined (H) | +0.26504 | +0.24954 | +0.01550 (+0.01250 to +0.01850) | +0.01501 (+0.01133 to +0.01869) |

The control injects an unrelated rhythm and still reads at the original listed times with the original weights and group labels. All six levels had positive lower bounds both before and after subtracting the paired control. With equal weights the listed 95% intervals were +0.10551 to +0.15663 for E, +0.09409 to +0.14283 for L and +0.21966 to +0.27941 for H.

- Earlier contributions were positive in all 32 records and later contributions in 31 under both rules. Run 194 gave L = -0.05323 locally and -0.05189 with equal weights. Local weighting reduced L in runs 192, 194 and 223.
- The combined local advantage stayed between +0.01481 and +0.01590 when omitting one record at a time. Recomputing all weights with each of the 2,352 distinct marks counted once gave +0.01548.
- At O, H averaged +0.26719 locally and +0.25169 with equal weights. At B the means were +0.00215 under both rules to five decimal places. O accounted for 28,417 of 147,456 occurrences. All 18 windows without O were retained.

## Where the difference comes from

For one group, let x be the contribution before weighting, a the local inverse length, and A the overall mean weight. The difference between local and equal means is the sum of two quantities. The first is the population covariance of a and x within the group. The second is the group's mean x times the difference between its mean weight and A. We checked these identities separately for O and B before taking the difference between groups.

| Part of H at 10 Hz D2 | Listed (95% interval) | After control (95% interval) |
| --- | ---: | ---: |
| Within groups, local minus group | +0.01613 (+0.01350 to +0.01877) | +0.01564 (+0.01242 to +0.01886) |
| Between groups, group minus equal | -0.00063 (-0.00193 to +0.00067) | -0.00063 (-0.00192 to +0.00066) |

The group calculation gave H = +0.24890. The within-group association had a positive direction after control. The contribution from different group means was unresolved. This decomposition alone cannot tell us why weight and contribution vary together.

One clue is the late sampling method. With linear sampling, local minus equal H averaged +0.03229 and +0.03157 for linear and nearest training respectively. With nearest sampling the corresponding means were -0.00107 and -0.00079. These are descriptive differences from the planned method breakdown. A next test could estimate the expected weight at each fractional sample position using independent noise draws. This would preserve the dependence on where the mark falls between samples while removing the particular noise realization at each mark.

## Other settings and replay

| Fresh records | Local H | Equal H | Local minus equal (95% interval) | After control |
| --- | ---: | ---: | ---: | ---: |
| 10 Hz raw | +0.04450 | +0.04396 | +0.00053 (-0.00043 to +0.00150) | -0.00044 |
| 12.5 Hz D2 | -0.10460 | -0.11935 | +0.01475 (+0.00293 to +0.02657) | +0.01733 |
| 12.5 Hz raw | +0.01276 | +0.01315 | -0.00039 (-0.00153 to +0.00076) | -0.00076 |

At 12.5 Hz D2 the combined contribution was negative with both rules. Local weights made it less negative. Here the difference in group means contributed +0.01197 after control (+0.00071 to +0.02323). The within-group contribution was unresolved after control (+0.00537, interval -0.00025 to +0.01098). Only 1,604 occurrences qualified for O and 2,374 windows lacked O. Both raw settings left the direction of the local minus equal difference unresolved.

The exploratory replay on 160-191 reproduced all 16 targets from #4931. At 10 Hz D2 the local minus equal H was +0.01745 (+0.01376 to +0.02114). At 12.5 Hz D2 it was -0.00138 (-0.01653 to +0.01376). The positive difference in the fresh 12.5 Hz batch therefore lacks support from the replay batch. We did not pool batches or rates.

Each two-sided 95% Monte Carlo t interval uses 32 independent simulated records per batch. Within a record we pooled group occurrences over two 48-mark windows per block sharing 47 marks, across 48 blocks. We averaged over 16 placements, two early templates and four methods. Rates share schedules. Intervals are individual, without multiplicity adjustment. All controls passed, with no ties, exclusions or changes to the decision rules.

Only ordinary full signals supplied choices against reversed gaps. The ordinary late F minus G accuracy change was +0.92723 percentage points at 10 Hz D2. The weighting comparisons estimate contributions to a score. They cannot establish better accuracy, field timing or a response by a whale.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-weights/test_weights.py
python3 -I experiments/pulse-weights/weights.py
```

Expect eight tests. Under `Hz 10 D2 first 192` look for `equal H 0.2495356 0.2196645 0.2794067`, `gap H 0.0155003 0.0124991 0.0185015` and `both contributions persist supported`. I denotes raw samples. L and N in method pairs denote linear and nearest, training first. Ten helper programs are unchanged from #4931.

A separate implementation regenerated both batches without importing the experiment programs. It computed the weights by explicitly joining both windows and evaluated noisy reads separately. Across 1,233,125,376 paired term changes on the two scales, the maximum absolute difference was below 3e-14. Per-record estimates including the two parts of the difference agreed within 1e-12. All ordinary unshifted choices agreed, as did vote totals and tie counts at all nine shifts.
