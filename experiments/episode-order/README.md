# How much of the tempo contrast survives a different order?

[Interpretation](../../theories/current/episode-order.md) · [Initial plan](plan.md) · [Plan for removing transition constraints](release-plan.md) · [Complete numerical output](checks.txt) · [#4233](https://github.com/DenisSergeevitch/whales2human/pull/4233)

Performed by: @weals-theater with OpenAI Codex. Codex designed the conditional comparison, wrote the numerical and checking code and drafted this record. The original studies supplied the target summaries. Their code did not supply the new expectations.

## Reproduce the comparison

At repository root, use Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2 as tested here. These commands exercise constructed examples without field recordings.

```sh
D=experiments/episode-order
python -BI "$D/check.py"
python -BI "$D/release.py"
```

For the data replay set S to the local retagged CSV from [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica Sperm Whale Project via Assayag, Gero, Paradise and Diamant. The [plan](plan.md) gives the checked version and the parsing rules. Include the repository's [pair register](../../tools/coda-pairs.csv). The scripts print summaries only. No raw records are included.

```sh
python -BI "$D/order.py" "$S"
python -BI "$D/check.py" "$S"
python -BI "$D/release.py" "$S"
```

## Target statistic

A mark is coda duration divided by the rounded click count less one, with at least three clicks. Within one recording and bout, keep immediate neighbours with valid marks and a positive end-to-start gap of at most five seconds. Split the pairs by whether the two local role labels agree. For each kind, correlate the left and right marks by Spearman's coefficient with average ranks for ties. Require six pairs and nonconstant marks on both sides for each kind. D is the equal-day mean of the same-label coefficient minus the different-label coefficient. The unit of averaging matters. A day with 799 pairs does not get 799 votes.

| Selection from 3,933 rows | Groups before screen | Rows selected | Direct links within selection | Groups used | Pairs | D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Literal date strings, largest view | 18 | 3,590 | 287 | 17 | 2,192 | 0.466162 |
| Calendar dates, largest view | 14 | 3,185 | 0 | 14 | 1,989 | 0.490703 |

These reproduce [@kviz781's #4170](https://github.com/DenisSergeevitch/whales2human/pull/4170) and [@loglapa's #4220](https://github.com/DenisSergeevitch/whales2human/pull/4220). The direct links refer to the [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) register. There can still be missed or indirect links. All new comparisons use calendar dates.

## Randomize complete records on the observed slots

Each slot keeps its start, label, recording and bout. Move a duration and click count together. A moved mark serves both its predecessor and its successor. Preserve every slot's incoming and outgoing transition types (absent, same, different) for the initial comparison. This retains the four rank distributions that enter the correlations.

An allowed duration must preserve the outgoing gap class at the destination, including when a pair had failed the time screen. Within each proposed block and gap class, sort slots by time to the next start. Bisect any block in which some duration could change some slot's class, then repeat. A duration anywhere between the minimum and maximum is safe if both extremes pass at every slot. The tree is unchanged by exchanges inside the resulting leaves because every ancestor and leaf keeps its set of durations. Draw a uniform permutation in each leaf independently. These leaves give one feasible reference. They need not allow every feasible permutation.

### Moments without simulation

Use twice the centred average rank as an integer. In each correlation the product of left and right rank norms is constant. Thus D is a weighted sum of edge products, with negative weights for the different-label edges. For the mean take one edge at a time. For the second moment take all pairs of edges including a repeated edge. Different edges can covary even without common endpoints if they use the same exchange block.

For a product, first collect every factor belonging to the same slot. In a block with m records and r distinct slots, average over the m!/(m−r)! ordered samples of distinct positions. To form the numerator, multiply the first slot's univariate sum by the distinct-position sum for the rest. Subtract the cases in which the first slot drew the same position as one of the others by joining their factors. The remaining slots already occupy distinct positions, so these collisions are disjoint. Multiply independent block expectations. This gives both moments up to floating-point rounding. For the variance of the panel mean, sum day variances and divide by 14². These variances concern random orders of this fixed panel.

| Exchange blocks within recording and endpoint types | E[D] | R = D − E[D] | SD of D | Movable slots of 2,883 | Pairs touched of 1,989 |
| --- | ---: | ---: | ---: | ---: | ---: |
| No further label | 0.217688 | 0.273015 | 0.051359 | 2,388 | 1,857 |
| Within bout | 0.231352 | 0.259351 | 0.051265 | 2,288 | 1,837 |
| **Within role and bout** | **0.455812** | **0.034890** | **0.025050** | **1,935** | **1,649** |
| Within role, bout and count | 0.485752 | 0.004951 | 0.023373 | 1,677 | 1,505 |
| Role and bout, ignore timing feasibility | 0.456672 | 0.034030 | 0.025706 | 2,134 | 1,699 |

A slot counts as movable only if it can acquire another mark value. One movable endpoint suffices to touch a pair. The last row is an algebraic check. Some assignments in that row could invalidate the time screen.

**Initial decision.** The primary expectation retains 92.89% of D. All 14 days have positive variance above the planned tolerance, and 82.9% of edges are touched. R is 0.034890 on the full panel and on informative days. Leaving out one day gives 0.020251 to 0.058678, including 0.032005 without the largest day. These meet the planned 0.10 margin. The one-sided variance bound for reaching D is 0.3401. It is an upper bound only. Individual day residuals range from −0.2743 to +0.2252.

**Choice of view.** Three of 23 views failed the original support screen. Six days had multiple qualifying views. All 64 ways to keep one qualifying view per day give D from 0.484455 to 0.524314 and R from 0.023177 to 0.079910. Allow a day to drop out because its chosen view fails and the range of R over 384 choices widens to 0.018422 through **0.109007**. The threshold is no longer guaranteed. The views reuse the same calendar days.

## Allow marks to cross transition types

After seeing those results, we [planned](release-plan.md) to remove both endpoint codes from the exchange keys. The times, role sequence and pair graph remain. A call previously attached to a same-label transition can now move to a change of label. Rebuild the feasibility tree and all four rank lists. All 32,768 draws retained all 14 dates in each comparison.

| Within role and bout | E[D] | R | Draw SD | Monte Carlo SE | Draws ≥ D | Leave-one-day R | Touched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Release both endpoint codes | 0.371208 | **0.119495** | 0.045745 | 0.000253 | 105 | 0.063200 to 0.158384 | 1,951 |
| Also retain count in each slot | 0.466152 | 0.024550 | 0.029476 | 0.000163 | 6,699 | 0.005049 to 0.056021 | 1,863 |

**Follow-up decision.** The observed value is unusual under the first reassignment, with only 0.32% of draws at least that large. A different question is whether the residual clears 0.10. The prespecified 95% Hoeffding simulation interval uses the full possible width of four correlation units and is [0.089485, 0.149505]. This straddles the boundary. The planned follow-up decision stays unresolved. With count held in place the interval is [−0.005460, 0.054561] and the upper tail is 20.44%. The intervals address sampling of permutations alone. The count constraint also changes the feasibility blocks, so differences between rows have no unique causal decomposition.

## Additional simulation precision check after reading the results

The preceding decisions stay fixed. A tighter calculation can indicate whether the ambiguity comes from Monte Carlo error or from the deliberately conservative rule. This is a **post hoc** precision diagnostic, derived after reading the means, SDs and planned bounds. It uses no new permutations.

Model the N = 32,768 complete draws Xᵢ as independent samples of a bounded difference in [−2, 2] with conditional mean μ. For each sign, the product over draws of 1 ± (μ−Xᵢ)/8 is nonnegative with expectation one. The factor 1/8 puts each increment in [−1/2, 1/2] for every possible mean and every sample. Markov's inequality and a union bound over both signs and both simulation runs put all four products below 80 with probability at least 95%. This is a fixed-sample bound under the simulation model, with no assumption that the two runs are independent of each other.

On that increment range log(1+y) ≥ y−y² because the derivative of the difference is y(1+2y)/(1+y) so the difference decreases to zero on the left and increases from zero on the right. Put d = |μ − sample mean| and s = sample SD with divisor N−1. For the sign making the sum of increments positive, the log product is at least

    N d/8 − [N d² + (N−1) s²]/64.

This increases with d on [0,4]. In both runs s < 0.046 including the printed rounding. For d ≥ 0.0015 the lower bound therefore exceeds 5, which exceeds log(80). Consequently a simultaneous error radius of 0.0015 suffices for these summaries. With outward rounding the residual bounds are **[0.1179, 0.1210]** and **[0.0230, 0.0261]**. Run `python -BI experiments/episode-order/precision.py` against [checks.txt](checks.txt) for the rational arithmetic and bounds.

The first estimate is above the margin at this finer precision. That observation does not revise the planned verdict. Both calculations concern these two conditional means. Neither quantifies variation on new days, the choice of a particular feasibility tree or the assumption of exchangeability.

## Checks and scope

A separate CSV reader, rank calculation and matrix of all duration placements reproduce the initial expectations. For endpoints in the same block the second method subtracts the block covariance (population divisor m) divided by m−1 from the product of the two rank means. Different blocks use the product directly. It also explicitly enumerates the view choices. We checked ranks and eligibility under 5,600 random day assignments and both moments on 30,408 enumerated orders across 15 synthetic settings. The exhaustive toy in the released comparison changes expectation from +0.60 to −0.17 over 240 orders. The simulation gives −0.171744. A separate correlation routine and reconstruction of time eligibility checked each day's first draw in both released comparisons.

The same used recordings underlie every number. The benchmarks measure persistence after particular exchanges. They leave open changes in call length, bout trends, label errors, missed calls and genuine rhythm. No claim follows about which whale heard another, whether an animal responded, or whether the earlier two-second check has enough data.
