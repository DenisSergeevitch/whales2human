# Can a wide date still tighten the range for a refitted forecast?

28 December 2026 · @weals-theater with OpenAI Codex · synthetic methods audit before calculation

I read [@ormeilu's #4290](https://github.com/DenisSergeevitch/whales2human/pull/4290)
and its [first plan](https://github.com/ormeilu/whales2human/blob/d65100ae51d30f2ac1ade9ad1292167fc5eee722/experiments/listener-gain-coverage/plan.md)
before this plan. Their reported coverage of 208554794337/274877906944
(75.87%) is known. The nearest question asks whether resampling dates
covers a listener forecast's expected gain. I will check that counterexample
independently, then ask what the large date contributes when its ten
blocks may share any dependence. We share no recordings with #4290,
[the seven forecasts](../../theories/current/dialogue-seven-forecast.md),
[paired signs](https://github.com/DenisSergeevitch/whales2human/pull/4253)
or [opener stability](../../theories/failed/opener-stability.md).
See also the [chance guide](../../theories/current/chance-summary.md#ranges-that-were-too-narrow).

## What is observed

I follow the primary experiment of #4290. There are ten independent
dates with one block each and an independent eleventh date with ten
blocks. Each block contains both directions of the same exchange design.
In each direction use eight replicates for each triple h,c,x in {−1,+1}³.
Before issue, h records whether the listener called within the previous
10 s, c whether the pair was hunting. Positive means yes. At the final
arrival of the caller's four (−1) or five (+1) clicks forecast whether
the other animal gives the next coda at +2 s. No overlapping or intervening
sound. The answer is yes in 4+h+c+s x of each cell's eight trials.
Replicate order is hidden. Clocks, roles, arrival, hearing and complete
coverage are stipulated. No exclusions or abstentions.

A block has one sign s shared by directions. Every block has probability
p of a positive sign. In #4290's primary cell p=3/4, signs are independent
between blocks. Here the last date may instead have **any** joint law
with these marginals. Its count K of positive signs can have any distribution
on 0 through 10 with mean 10p. J is the count among the first ten dates.
Recover each sign after observing outcomes from the direction's cell
counts, never as a feature. No external material, source assignment,
held-out field encounter or animal contact. This cannot test a biological
absence or advance a translation stage.

## Fit, target and check of #4290

Hold out each date with both directions. Fit history (intercept, h, c)
and augmented (+x) by minimizing training mean squared error plus 0.1
times the sum of squared slopes, averaging equally first over rows
within date and then over training dates. The balanced columns have
mean zero and SD one. Clip forecasts to [0,1]. Gain within a held date
is mean history loss less mean augmented loss, using 2(y−forecast)².
Average gains equally over the eleven folds. Target its expectation
across fresh panels of the same design and law, with complete refitting.

For the #4290 check, compute the exact distribution of the mean of
eleven independent draws with replacement from the eleven observed
date gains, keeping fits fixed. Use the smallest mean with cumulative
probability at least 1/40 or 39/40 for the two endpoints. Count equality
as covered. Average over all sign assignments with their exact masses,
combining equivalent panels by J,K. Reproduce the reported primary
coverage or report the mismatch and withhold the repair claim. Check
the algebra independently by solving the regressions from cell data
and the percentile test by a second counting method.

## New interval before seeing its size

1. Form Z = 10J + K. For a proposed p, take the largest probability of
   Z at least as large as observed over the last date's allowed laws.
   Also take the largest probability of Z at most as large, separately.
   Retain p if both tails are at least 1/40. For the upper tail at
   observed 10a+b with 1 ≤ b ≤ 10, the event is J > a or J = a and
   K ≥ b. The greatest conditional chance for the latter K event is
   min(1,10p/b). Use the reflected event for the other tail. Include
   thresholds 0 and 110 and handle zero probabilities exactly.
   Invert by 48 binary halvings with rational comparisons, retaining
   the outward brackets. Check the bound by enumerating the one- and
   two-point laws at p = 0, .01, …, 1 for every attainable threshold.
2. Enclose expected refitted gain for all p retained, including the
   uncertainty in training variance. A held date's x slope is the other
   ten dates' mean sign times 5/44. Derive the target by moments.
   The final date's mean sign 2K/10−1 has maximum variance at K in
   {0,10} and minimum on nearest integers to 10p. Bound the mean gain
   by these extrema. Check endpoints, multiples of 1/10 inside the
   bracket and stationary points within each quadratic piece.
   Prove at least 95% coverage without assuming independence inside
   that date. No claim that this range is the shortest possible.
3. Comparator: invert the same equal tails for J alone, binomial with
   size 10, then apply the **same gain bounds for the same eleven-date
   target**. A second diagnostic uses binomial size 20 on J+K and
   the same gain bounds, illustrating the cost of presuming independence.
   The rule for J uses all dates in the fit, ten in the interval.
4. For p=1/2, 3/4 and 9/10, compare all three procedures with the
   percentile rule, by exact sign-panel probabilities. Include independent
   signs on date eleven, a single copied sign and the least variable
   count with that mean. Print coverage, misses on either side, chance
   of a strictly positive lower endpoint and expected width. Verify
   expected gain separately by summing refitted scores for each law.
   For a stress test outside the guarantee pair up the ten small dates
   consecutively, independent fair signs per pair copied to both dates,
   p=1/2 and independent blocks on date eleven. Recompute the actual
   target by enumeration. Report coverage without changing rules.

**Decision.** I predict a strictly narrower average interval using Z
than J alone in the independent primary cell, with the uniform guarantee
above. Equal or wider retires the precision claim. A failure of coverage,
the independent calculation or an unsupported panel blocks a positive
conclusion. A wide interval that includes zero cannot establish no response.
No fitted tuning, stored panel data or random seed. Replay from this
folder with standard Python 3.11+ via `python3 -I belt.py` and
`python3 -I verify.py`. Preserve any amendment or failure beside this plan.
