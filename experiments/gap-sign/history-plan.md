# T-4044 · How much can the same nearby marks narrow the lower bound?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up after the [first calculation](plan.md). The unlimited-history
bounds at p = 3/4 were 376 and 47. They allow opposite extreme posterior
means in the two models despite observing **the same** history. Also the
dyadic sufficient sizes agreed for one and four candidate contrasts.
Keep these results. Try to tighten the information bound and measure
the cost of selection within the same sufficient-size rule.

## Keep the nearest observations together

Keep the constructed family, alternatives, units, information model
and false-declaration rule. For each free query condition on the
recorded label at each end and up to two further labels moving away
from it on each side. Each internal edge of a side is either unqueried,
known adjacent or known nonadjacent. Use exactly the available labels
when fewer than three. The two candidate models must use the same
label and query pattern. Still give them independent extremal values
for the older history beyond three labels.

For each model separately, if a side is shorter than three labels,
start its predicted signed role mean at zero. For three labels start
in [−γb,γb], using the original infinite-history bound. This includes
a list ending exactly there. Work toward the queried edge. A reported
sign x updates a predicted mean m to (m+tx)/(1+mtx). A transition
multiplies the updated mean by k, 2kz or 2k(1−z) for the three query
states in the order above. Bound the image by evaluating both endpoints.
The matrices are symmetric, so reverse the right side.

Combine every left history with every right one. Use the product
interval of the two means to bound the probability of the queried bit
in each model. Maximize the same divergence upper bound over endpoint
pairs of these two intervals. Intersect with the earlier bound by taking
the smaller of the two upper bounds on information. Use exact arithmetic
or outward rounding. Check the resulting per-history bound separately
on all histories from lengths 2 through 5 in the first plan. Expect a
strictly higher lower bound on required verifications for each alternative
at p = 3/4. A tie defeats this expectation.

## Refine the sufficient size only

For each informative accuracy, each alternative and one or four
contrasts, find the smallest integer m = n ≥ 64 passing the original
interval **power certificate**, using the passing dyadic size as the
upper endpoint. Every prescribed radius decreases or stays fixed
under upward rounding as n increases. Interval images of subsets
remain subsets under the same arithmetic, squares and clipping.
The winning-contrast and sign checks require strict separation, which
persists under inclusion. The screen failure bound also decreases.
Thus bisection applies to this sufficient condition. Check both this
size and its predecessor. Report the ratio for four versus one.
No monotonicity assumption on actual power, on binomial cutoffs, or
on a fixed realization of a sample. No additional biological claim.

Run `python3 -I experiments/gap-sign/history.py`. Preserve disagreements.
