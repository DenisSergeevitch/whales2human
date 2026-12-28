# Could a different multiplier have passed?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

This is a post-result extension. The [first plan](plan.md) specified
doubling a conditional odds ratio with marginal forecasts fixed.
The primary gain was about −0.000072 nat per opportunity against a
target of +0.001. Halving also lost. I have not yet scored any other
factor. Both pre-cue and stale controls scored higher than doubling.

A failed step of size two need not rule out a smaller change. I
expect that even an analyst who knows all the outcomes cannot reach
the target with **any common positive multiplier**, including those
below one. I will check this using an upper bound rather than fitting
yet another forecast. This asks how much information could be gained
in this one-dimensional family on these records alone.

## Computation

Keep every primary held prediction, observation, date weight and C flag
unchanged. Let u be the log multiplier for C rows only, covering the
entire real line. Recompute the mean log gain in the first plan. E and
uncued observations have zero change and keep their original weight.
On the other rows the two diagonal cells increase with u and both
off-diagonal cells decrease. On any interval, including an unbounded
one, evaluate each row at its own favourable endpoint for an upper
bound. At infinite endpoints use the feasible limits for x. Check
the opposite corners for the derivative identity from implicit
differentiation and compute the derivative at zero.

Independently verify using the fact that the absolute second derivative
of each log cell probability is at most 2. To see the bound, put
h = 1 / sum(1 / c) over the four non-E proportions c. Each c has
derivative s h with s its diagonal sign. Hence |h'| is at most
h³ sum(1 / c²), bounded by h. Apply h ≤ c to the log derivative
s h / c. Linear interpolation over width d therefore errs by at
most d²/4 times the total score weight of affected rows.

Compare factor ranges [1,infinity) and (0,1] separately. Bracket
the best score to within 0.000002 nat using the curvature bound,
or demonstrate it below 0.00099 via the endpoint bound on an
adaptive grid. Extend tails until excluded or identify an unresolved
tail. Treat the fitted binary64 marginal probabilities and fitted K
as given. Include an independent check with guarded high precision
on the endpoint-based below-target result. If the threshold is
reachable, show a witness factor instead. Report whether a positive
gain is possible even below the target.

For comparison run the same scalar search with the stale flag and
the future flag in place of C, separately, at unchanged full-sample
weights. Report the primary gain envelope with one held group
omitted at a time without retraining. A larger value on a subset
is evidence of sensitivity to the date mix. These comparisons are
descriptive, with no new evidential threshold or independent sample.
The bound does not cover changing the margins, cutoff, time alignment,
or using different factors in different states.
