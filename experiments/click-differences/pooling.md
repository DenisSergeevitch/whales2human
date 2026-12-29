# Which moments must be reproduced together?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· post hoc distinction after [the pooled tests](correlation.md)

I have seen the separate date summaries and correlated-error certificates.
The [original plan](plan.md) first averages matrices, then fits each
result. Its stability test failed. This additional check keeps that
failure. Fitting the average discards information when the assumptions
are meant to hold separately by date. A zero lower bound for an average
matrix need not reproduce each date. Likewise one correlation budget
for the pooled matrix might not suffice on every date.

Use exactly the three selections and dates above. For each encounter
and the entire panel, identify the weighted mean of the three middle
variances subject to **each date matrix** being fitted separately.
Allow different variances by date. If all dates are feasible, average
the lower and upper endpoints separately with the original weights.
Otherwise report incompatibility. Compare to first averaging the
matrices. Repeat under the same optional one-deletion-per-date rule
on the primary sample. Check all date combinations independently and
report whether every fit is feasible and keeps a positive lower bound.

For the primary panel and the intersection, also bound the smallest
single cap on absolute correlations allowing zero middle variance
**on every date**, allowing different covariances by date. Take the
largest of the date-specific certified lower bounds and likewise the
largest upper bound within each requested group. This compares
information retained by different summaries. It adds no new biological
observations or statistical rejection criterion.
