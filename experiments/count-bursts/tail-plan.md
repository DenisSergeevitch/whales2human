# A finite tail check for T-4274

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Supplement to the [plan](plan.md), written after the draft opened
and before any new calculation on the rows. The primary thresholds,
Cantelli bound and decision stand. A conservative bound might miss
a small randomization tail. How close can we get to counting it?

For both exchanges that preserve edge eligibility, compute the exact
joint distribution of the two integer match totals within each date.
Assign one binary variable to each movable pair of unlike counts.
Resolve each edge once the last variable affecting it is assigned.
Carry a variable forward only until its last use. Count equally likely
assignments with the same remaining choices and totals together. Cross
check the mean and variance against the signed polynomial, and the
whole distribution against enumeration on small examples.

For each date report the probability of reaching or exceeding the
observed contrast. Also compute the exact distribution of the number
of dates above their respective conditional expectations and its upper
tail at the observed number. A date may have ties or an asymmetric
distribution.

For the equal-date contrast, bracket the probability of reaching or
exceeding the observation. Subtract the observed contrast separately
within each date. Round each difference down and up on the grid
of multiples of 1/1024, then convolve the date distributions for
the lower and upper events. Use integer weights and exact arithmetic
including the rounding of the differences. Report a conservative
interval with endpoints displayed outwards. If a day exceeds one
million distinct active states or an exact convolution exceeds
100 million bits in packed representation, report the computational
limit or a coarser certified bound. Do not select a phase or replace
the primary decision using these results.
