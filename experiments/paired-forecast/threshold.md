# How often could the score clear its threshold?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory review check.** We had seen the outcomes, the
[review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4093#pullrequestreview-6529548240) and its simulated frequencies.
We checked that conditional question by summing probabilities.
All inputs, exclusions, training folds and scores are as in the
[original replay](README.md). No new observations.

The cue is present in 661 of 4,852 windows. For a cue with an
early or continuing click (E) both forecasts give exactly the same
probability to each of the two outcomes. Keep E fixed. Only **361
windows** can change the gain, 7.44% of windows and 7.61% of the
group-weighted mass. The synthetic pilot used 17.5%.

In each of those 361 windows normalize the first four probabilities
of the reference and the doubled-odds-ratio forecast separately,
giving p and q. These are the probabilities conditional on a non-E
window. Draw one of the four outcomes with probabilities p in one
scenario, q in the other. Score outcome j by log(q(j)/p(j)). The
total non-E probability agrees across forecasts, so normalization
does not change the score. The grid step is 10⁻⁸ nat after weighting.

| Conditional scenario | Mean gain | SD | Probability of gain ≥ 0.001 |
| --- | ---: | ---: | ---: |
| Reference is right | −0.000375582 | 0.000821662 | 4.20–4.23% |
| Doubled odds ratio is right | +0.000365966 | 0.000790686 | 21.18–21.26% |

The observed gain was −0.000071670. It lies between the two conditional
means. Even under the proposed alternative about four trials in five
would miss this one threshold in the thought experiment. The additional
requirements can only reduce the chance of passing. The original
forecast remains retired.

## What the calculation keeps fixed

Keep the sample, event flags and fitted probabilities. Give each
held group equal weight and each window equal weight within its
group, including those where the forecasts agree. Assume the
redrawn outcomes are mutually independent. Sum the expectations
of the weighted gains and add their variances before taking the
square root. Dependence would change those variances.

For the threshold calculation let a window's possible weighted gains
be g(j), with outcome probabilities p(j). Subtract the smallest gain
and divide by the grid step. Round each result to the nearest integer
k(j) and keep the smallest and largest residuals g(j) − step × k(j).
Start with mass one at zero. For each window add a copy of the
previous distribution shifted by k(j) and weighted by p(j) for
every outcome j. Sum the lower residuals across windows and do the
same for the upper ones. Applying these two offsets to the final
grid brackets the tail before rounding. The program pads the score
comparison by 10⁻¹² each way and checks mass and mean. The limits
cover grid rounding for fixed predictions. Computation uses floating
point and the limits do not certify the precision of the fitted model.

This checks one score threshold conditional on the fitted data.
The forecasts are not refit in the thought experiment, and overlapping
windows need not behave like independent draws. It provides neither a
power estimate for future encounters nor a biological effect bound.

From the project root use the [same software and paths](README.md).

```sh
python3 -IB experiments/paired-forecast/threshold.py "$S19A" "$S06" --all-files
```
