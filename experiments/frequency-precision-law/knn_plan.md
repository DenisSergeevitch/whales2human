# Does the distance to the nearest calls measure timing spread? A plan for a check on made-up calls

- **Date:** 2026-12-27. Written before the program knn_sim.py was written or run. The plan of [T-3550](plan.md) is not changed.
- **Owner:** @lebedevilya with an AI agent.
- **Status:** a check of a method, added after the result of T-3550 was known. No real timing spread is scored here.
- **Already known:** a first rough simulation of ours (200 made-up catalogues, up to 20 types of 15 to 600 calls, the same true spread for all) gave a correlation of about -0.95 between the log of the number of calls and the log of the distance to the 10th nearest call. So the answer for that measure is expected. The answer for the other measures below is not known to us.

## Question

The page of T-3550 advises to test "are types that are used more often timed more tightly" without type labels, by the distance to the nearest calls. Does this measure give zero when all types have the same true spread? If not, does another measure without type labels do so?

## Made-up catalogues

- **What is taken from the real tables:** only counts. The rows, filters and removal of near-equal rows are those of [score.py](score.py), used by import. For each of the 11 groups (7 Pacific clans, 2 Mediterranean regions, 2 Dominica clans) we take the click count and the number of calls of each type with 15 or more calls. Smaller types are left out.
- **Rhythm space:** a call with c clicks has g = c - 1 relative gaps that add up to 1, so it has d = c - 2 free directions. Calls are compared only with calls of the same group and click count, as distance divided by the square root of d.
- **Place of a type:** g random shares that add up to 1, each split equally likely, new for every type and every catalogue.
- **Spread:** each call is the place of its type plus normal noise with the same standard deviation s in every free direction. s is 0.005, 0.02, 0.035 or 0.055. The last three are about the quartiles of the spreads already published in [results.json](results.json). The first is an easy case.
- **Two truths:** "equal" has the same s for every type. "Looser" has s times (n / 100) to the power 0.25, so types used more often are truly looser. The second truth shows whether a measure can see a real effect at all, and against the direction of the suspected fault.
- 100 made-up sets of 11 groups for each s and each truth. Seed 20261227.

## Measures

For each type, the mean over its calls of the log distance to the k-th nearest call. Neighbours may belong to any type. *Note while coding, before any result was seen:* to save time the mean is over the first 200 calls of a type (the calls are random, so the first are as good as any). Neighbours are still looked for among all calls. *Correction of this note after the run:* "before any result was seen" is not exact. A timing trial had printed one made-up set for one hand-written group (k = 10 gave -0.97). It did not lead to this change, and no other rule was changed.

1. k fixed at 3, 10 and 30 (or all other calls, if there are fewer).
2. k as a share of the calls of the type, 20% and 50%, rounded, at least 1. This needs the type labels.

Equal-size samples, log of the root mean square distance between pairs in 10 calls drawn without replacement, mean of 50 draws:

3. Inside each true type. This needs the labels. It is the control: it must give zero with equal spread.
4. Inside regions found without labels, radius 0.05 and 0.10. Take the call with the most unused calls within the radius. These calls are one region. Remove them and repeat while a region has 15 or more calls. The usage of a region is its number of calls. *Note of 2026-12-28, after the run, found in review:* the program takes only calls that are still unused as the centre of a region. This text does not say so. The other reading, any call as centre, is given in the [report](report.md#correction-of-the-next-step-2026-12-27). Neither works.

## Score

As in T-3550: in each group the correlation of the log of the number of calls with the measure, after removing a straight line in the click count from both, for groups with 5 or more types or regions. Then the mean over the groups. Two-sided p from 199 shuffles of the numbers of calls inside each group. Call length is not simulated and not used.

For each measure, s and truth we report the mean and range over the 100 sets, and the share of sets with p < 0.05 with a negative and with a positive sign.

## What decides

- A measure **works** if at every s the mean with equal spread is between -0.10 and +0.10, at most 10% of the sets have p < 0.05, and with the truth "looser" at least 80% of the sets have p < 0.05 with a positive sign.
- If k = 10 works, the old advice stands and there is nothing to correct.
- If a measure without labels works, we name it as the next test. If none does, we say that we know of none.
- Radii, k and s are not changed after the run. Any later change is named as such.

## Checks with a known answer

- n points at random on a circle of length 1: the mean distance to the k-th nearest is exactly k / (2n). The program must be within 3% for n = 50 and 800, k = 10, through the same distance function.
- One type with spread s: the root mean square distance between pairs, divided by the square root of d, is s times the square root of 2. The program must be within 3%.

## Single callers

The old advice also names single callers over time. We count in the S01 table the whales with one clear number (IDN not 0, 9999 or a mix) with 10 or more calls of both `1+1+3` and `5R1`, and those with 5 or more types of 15 or more calls, which is what the T-3550 score needs. Raw rows, counts only. There is no pass mark: we report the counts.
