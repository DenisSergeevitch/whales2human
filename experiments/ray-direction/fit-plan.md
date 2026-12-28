# Can we exhibit one source in any of the remaining cases?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Dated extension to [plan.md](plan.md) for T-4103. The direction
test added 8 exclusions at the primary allowances, bringing the
total to 31, below the stronger target of ten new exclusions.
It retained the 19 stationary witnesses in T-4006. These results,
the earlier tables and the 58 remaining cases are known. No new
fit has been scored. Keep all earlier verdicts.

## Candidate generation

In the 58 remaining primary cases seek one fit using at most two
pulses. Use the same input versions, local clocks, sound speed,
straight rays and arbitrary missing paths. Preserve the exact
sampled positions of both marks before trying a common correction.
Use the direction test **only to propose assignments**. A failure
of the search leaves the case unresolved. Count any new examples
by date, station correction, source motion and overlap with earlier
two-location fits.

Use primary spacing bins in increasing order and lexicographic
interval groups as in T-4006. For each surviving direction group
reconstruct all compatible codes. Within each station use local time
order and codes 0,1,2,3 for first direct, first reflected, second
direct and second reflected. Recompute the two path intervals from
the bin, the earlier sample at that station and the original W.
Intersect repeated paths and tighten both by the allowed surface
excess. Require equality with that station's group. Take codes in
lexicographic order, first A then B then C then D, retaining only
the first occurrence of each eight-code tuple and its bin. Stop
after 32 different tuples, 64 surviving groups, 1000 groups passing
the old affine test or exhaustion, whichever comes first.

## Numerical proposals

For each tuple set g to c times the spacing bin midpoint and at least
0.002 m. Express arrival times in metres relative to the earliest mark.
Let k_i be the pulse index, zero or one, p_i the sampled station or
its mirror, and l_i the observed arrival minus k_i g. Use the first
minimum l_j as pivot. Fit a source displacement X and pivot range R
by ordinary least squares on

    2(p_i−p_j) · X + 2(l_i−l_j) R = |p_i−p_j|² − (l_i−l_j)².

Try p_j+X with depth clipped to [1,10000] m, then the horizontal
station centroid at 500 m depth. The initial first emission in range
units is the mean of l_i minus its predicted distance.

In each start use SciPy least_squares, trf, linear loss, unit parameter
scale, default stopping tolerances, at most 120 function evaluations
per stage. Keep source depth ≥ 0 and spacing g ≥ 0.0015 m.
Use these stages in order, starting each from the previous proposal.
Stop a case at its first exactly verified witness.

1. Stationary source, zero station shifts. Minimize the eight range
   residuals over position and both emission parameters.
2. Same variables, residuals replaced by signed excesses of absolute
   value over 1.44 m.
3. Add a common 3D shift per station, initially zero, and additional
   residuals for excess norm above 1.995 m and any corrected station
   depth below 0.005 m. Apply the shift before reflection.
4. Also allow a source displacement between pulses, initially zero,
   adding residuals for a second depth below 0.005 m and excess
   displacement above 9.95 g / c.

## Exact acceptance

Round source positions, displacements and station shifts to nearest mm
and both emission times to nearest µs, ties even. Validate with squared
integer ranges. Require positive station depths, nonnegative source
depths, a shared station shift ≤ 2 m, strictly positive pulse spacing
and speed ≤ 10 m/s between emission positions. Enforce each observed
mark within 1 ms at zero clock shift, exact code multiplicity and all
eight selected marks. Any such fit is a witness at the original primary
allowances. Recheck all new witnesses independently by direct square
roots or separate integer arithmetic. Keep coordinates, assignments,
times and source files outside the public tree. Only aggregate counts
and methods are shared. Search totals can depend on numerical libraries.
There is no claim of a unique solution, minimum movement or calibration
of the position allowances.
