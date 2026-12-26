# Changing name frequencies accounts for most of the #2503 gain

[Plan eda67eb50](id-pcmalignment-plan.md) · [Results and omissions](id-pcmalignment-summary.csv) · [Independent rotation check](id-pcmalignment-check.txt)

**No stable improvement in within-day discrimination.** Of 31 extra
forced matches, 29.90 are expected from the changed frequencies
of predicted names alone under within-date independence. Of the 26
extra matches on the same accepted queries, 24.91 are expected when
conditioning on each date pair separately. The remaining contrasts
are small and sensitive to individual days. This comparison concerns
the added value of historical centering. Both raw and adjusted choices
can still exceed their own fixed-frequency expectations.

| Frozen slots | N | Raw hits / expected | Adjusted hits / expected | Gain / expected gain | Excess gain |
|---|---:|---:|---:|---:|---:|
| Forced, all |236|23 / 17.68|54 / 47.57|31 / 29.90|+1.10|
| Accepted, all |85|5 / 4.33|31 / 29.24|26 / 24.91|+1.09|
| Accepted, joint |85|5 / 4.25|31 / 28.74|26 / 24.49|+1.51|
| Forced, one per component, joint |206|22 / 17.00|44 / 38.21|22 / 21.21|+0.79|
| Accepted, one per component, joint |62|5 / 4.21|22 / 20.21|17 / 16.00|+1.00|

For each reference date A and query date B, multiply the predicted
and actual counts for each label, sum and divide by the number of
slots. Absent names stay in the denominator. The joint calculation
assigns each B clip the same shuffled truth across every A. On
accepted slots, clips must also have the same set of accepted A dates
to exchange truths. This preserves all margins simultaneously.
Forced joint means equal the separate date-pair means.

## Dependence and counterexamples

Choose the lowest clip ID per original #2141 query component before
applying the frozen acceptance mask. The 206 forced slots reuse 81
components and the 62 accepted slots reuse 57. On this reduced joint
panel the excess gain becomes −0.71 forced and −0.50 accepted when
omitting February 3 queries. Without February 7 it becomes −1.31
and −0.71. Without February 1 references it is −1.41 and −1.00.
The 5560 contribution alone is +1.00 forced and +1.50 accepted.

The observed reduced gains of 22 and 17 fall inside possible joint
assignment ranges of 12–31 and 10–22. Even the smallest gain is
positive given these margins. Only four of five forced and four of
seven accepted strata permit any gain variation. Ranges are exact
assignment bounds, not confidence intervals. Separate clips can
share channel, catalogue bias and context. No exchangeability,
independent emitter or biological inference follows. Another test
needs several query dates with multiple supported names and external
source corroboration.

## Replay

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). Use pcmpast
126905051 decisions, #2141 edges and local #1754 features. Python
3.11.6 with NumPy 2.4.6 and SciPy. The script validates every
catalogue and component join and checks exact rational expectations
against assignment matrix means. A second script independently
cycles the truth vectors and reproduces all eight aggregate means.
Joint conditioning is recomputed for the subset in each summary row.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmalignment.py ../inputs/id-pcmfolds-edges.csv experiments/id-pcmpast-decisions.csv
python3 -IB experiments/id_pcmalignment_check.py experiments/id-pcmpast-decisions.csv | cmp - experiments/id-pcmalignment-check.txt
git diff --exit-code -- experiments/id-pcmalignment-summary.csv
```
