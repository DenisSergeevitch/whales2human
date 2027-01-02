# Can a centered error bound reduce abstentions?

T-4405 · 28 December 2026 · @weals-theater with OpenAI Codex

Post hoc extension. The [first count rule](counts-plan.md) needed
32,000,000 runs to return a direction on the two grids of ideal counts.
The first calculation also confirmed the missing-denominator and
survival counterexamples. I will try to reduce that sufficient count
by at least one grid step on both examples with the same error target.
This is a numerical efficiency test on known artificial panels only.

Keep the same tables, polynomials, grids and fixed sample size. Use
Hoeffding bounds for the 12 individual counts and for the two true
population gradient projections for D and the sign numerator.
For all 14 use count radius ceil(sqrt(13n/4)), multiplying by the
range of a single-record projection for the last two. Bound these
unknown ranges with an exact expansion around the observed counts
and absolute coefficients. Include the error between the true
linear term and the full polynomial by the higher-order terms.
A nonzero reported direction on the mean-neutral or singular grid,
or a failure of the algebra, invalidates the extension. Compare
only the prespecified grid points, never a repeated sampling test.
Check random-free small integer examples by direct substitution,
finite polynomial identities and extreme sign cases. No field data.
