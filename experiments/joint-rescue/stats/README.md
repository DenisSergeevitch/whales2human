# Synthetic checks for a paired detector rule

Run from this directory with Python 3.12.16 and NumPy 2.3.5. The first two scripts use generated counts only. Neither reads any files or requires a network connection. Both print to standard output.

```sh
python3 -IB check.py
python3 -IB power.py
```

Compare the first output with [expected.txt](expected.txt). The second command is an optional approximation using only the Python standard library. The boundary example is a diagnostic constructed after exploring sample size, with no claim of prospective registration.

## Rule on one test set

Let gain be the error rate of A minus that of B among each detector's own answers. Both answer 80% of windows. Use 5,000 paired resamples of whole groups with replacement. Reset NumPy PCG64(291230) per design and call `integers(n, size=n)` once per resample. Use linear quantiles at zero-based index 4,999 times the probability. Require both of the following.

- The 5th percentile of overall gain strictly exceeds 0.02.
- The 98.75th percentile of B minus A error is strictly below 0.01 in **each** of four strata, target and background separately under echo and under a competing train.

A constant bootstrap statistic or an undefined denominator blocks a pass. In these examples all strata within a group have identical decision counts. The four upper bounds coincide. Each detector ranks its answered windows strictly above its abstentions. Each group contributes exactly 80% answered by each detector, so reranking each resample preserves these decisions.

## A boundary case with 21 independent groups

Each group contains 25 windows per stratum. The two tables in `boundary()` use rows for A and columns for B, ordered correct, wrong, abstain relative to the reference label. Every cell is occupied. In a positive group the detectors make 5 and 3 errors per 20 answers respectively. In a negative group they make 6 and 8. The four stratum gains and overall gain are all +0.10 or all −0.10, with independent positive probability 0.60 across groups. The true gain equals 0.02, so declaring a gain above that threshold is an error.

With r positive groups the gain is (2r − 21)/210. For each layout count positive groups in each bootstrap sample. The 5th percentile of this count divided by 21 must exceed 3/5 and the 1.25th percentile divided by 21 must exceed 9/20. The code uses integer arithmetic for both strict inequalities.

All 82,159 layouts with 15 through 20 positive groups are examined. At 15 no layout passes the gain requirement. Removing more positives can only decrease or preserve each ordered count. At 21 the bootstrap is constant. Each passing layout receives weight (3/5)^r (2/5)^(21−r). The pass probability is **9.54495680%** for this resampling schedule, conditional on the specified software and group ordering convention.

As a check without finite resampling noise, take the left inverse CDF for the ideal bootstrap. Conditional on r, the positive count has distribution Binomial(21, r/21). Require the probabilities of at most 12 and at most 9 positives to be below 0.05 and 0.0125 respectively. This gives **9.57182280%**.

For this independent two-point family an extra one-sided exact binomial test at 5% against positive probability at most 0.60 requires at least 17 positive groups. With the original nondegeneracy requirement the probability at the boundary falls to **3.69337001%**. This adjustment depends on the specified support and group model. The example establishes no error rate for field data or for two combined test sets.

## Same counts, different grouping

In `regroup()`, each of 40 groups has 10 slots per stratum. Redistribute slots 0 through 6 by a cyclic permutation specific to the slot. This preserves all window labels and both decisions, including abstentions. The extra errors of A span 14 groups instead of two. In both layouts A and B make 72 and 20 errors respectively in 1,280 answers each across 1,600 windows. The point gain is 13/320. The lower gain bound changes from −1/320 to 7/320. The four upper bounds change from 1/160 to −3/160. Thus the same two decision tables allow opposite numerical verdicts.

## Optional sample size sensitivity

In a separate model, each group has 80 shared answers in 100 windows. Four independent stratum gains of ±0.10 each carry weight 1/8 and have mean d. A fifth independent gain of ±0.10 carries weight 1/2 and has mean 0.08 − d. The overall mean is 0.04. A normal approximation uses the known scenario variances. It multiplies the four independent protection probabilities and combines their product with the overall probability by the union bound on failure.

At d = 0, +0.01 and −0.005, the approximate lower bound first reaches 80% at 1,480, 367 and 5,903 groups respectively. These are sensitivity examples only. Discreteness and finite resampling can change the crossing. No sample size for actual recordings is inferred.

## Optional N and V panel checks

This separate replay uses the synthetic detector arrays from the parent directory. Use the versions in [requirements.txt](../requirements.txt). From that parent directory run the following commands. Use the same work directory throughout. Skip the first two commands if the corresponding arrays have already been generated.

```sh
python3 -IB run.py train --work work
python3 -IB run.py panels --work work
python3 -IB stats/guard.py --work work
```

Compare stdout with [guard.txt](guard.txt). The last command also accepts `--panel N` or `--panel V`. It refits the fixed T and D2 models using [model.py](../model.py). Each panel comprises 11,250 generated pairs in nine equal blocks. Each pair is a background and a target with shared scene conditions. The resampling unit is the pair. Both detectors see exactly the same sampled pairs.

For each detector rank all 22,500 windows by descending distance of the predicted probability from 0.5. Ties use a shared permutation from PCG64(291229). A prediction of at least 0.5 means target. Each replicate draws 11,250 pairs with replacement from the full panel, then keeps the most confident 18,000 windows per detector. Cumulative multiplicities in rank order implement that selection, including partial retention of copies at the cutoff. The quota applies to the whole panel. Echo and competition are the fourth and fifth blocks. The separate mixed block contributes to overall gain only.

`point` reports observed proportions and `bound` reports the lower gain and four upper growth percentiles in the same units. FA means false alarms among answered backgrounds. Misses use answered targets. A verdict applies to the five numerical conditions together. These six synthetic comparisons are descriptive diagnostics. There is no adjustment across models and panels, and no claim of generalization to natural recordings.

This diagnostic uses an unstratified draw of pairs and a permutation for tie breaking. It is separate from tests that resample within mode and strength strata or require an answer on every window. The numerical rule is applied to each fixed pair of detectors. The S to R comparison can pass even when the comparison against the better aligned baseline XRg fails.
