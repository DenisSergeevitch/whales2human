# How often could the score clear its threshold?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory review check.** We had seen the outcomes, the
[review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4100#pullrequestreview-6529778422) and its simulated frequencies.
We checked that conditional question by summing probabilities.
All inputs, exclusions, training folds and scores are as in the
[original replay](README.md). No new observations.

Only **55 of 2,047 decisions** can change the gain, 2.69% by count
and 1.77% by group weight. Hold the groups and exposures fixed.
At each joint gap, let p be the reference probability of a return,
q = 1.5p/(1+0.5p) the update. Draw a return with probability p in
one scenario and q in the other. Score a binary outcome y by
(q−p)(2y−p−q). Thus the mean at that gap is −(q−p)² or +(q−p)²,
respectively. The unweighted mean of (q−p)² over just the gaps is
0.007158. The original score weights the full sample. The grid
step is 10⁻⁹ after weighting.

| Conditional scenario | Mean gain per 1,000 | SD per 1,000 | Probability of gain ≥ 1 per 1,000 |
| --- | ---: | ---: | ---: |
| Reference is right | −0.133808 | 0.261617 | about 0.00094% |
| 1.5× odds are right | +0.133808 | 0.275647 | 0.07234–0.07237% |

The observed gain was −0.354626 per 1,000. With the windows fixed the
**full** decision rule cannot pass in either scenario. It requires
60 joint gaps and there are 55. The original insufficient-support
verdict stands. Any future gap-only score would need a new plan.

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
python3 -IB experiments/joint-pause/threshold.py "$CLALL"
```
