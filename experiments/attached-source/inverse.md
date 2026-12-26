# How much radius releases the four-metre spacing constraint?

T-3495 · 26 December 2026 · exploratory extension after the
[original tests](plan.md)

The five-metre translating source already permits 8.283990 m
minimum spacing with direct arrivals. The three-metre version
permits 4.283990 m with the one reflection. At 3.13 m and direct
travel, even independent sources require a spacing below 3.783 m
at one instant. A preliminary attempt to fit the translating
source there failed. We have not optimized the required radius
with a four-metre spacing floor.

Keep every rule in the original plan. Use all direct, m ≥ 4 m
continuously. Minimize R for a single d, constant in world
coordinates. Predict a verified example at R ≤ 3.5 m. Report
the gap between the strongest necessary R and the smallest
certified fit. A gap below 0.15 m is the secondary target.
A failed search leaves a larger unresolved band. Keep the
five-metre and reflected fits visible regardless of the result.

Use the future bound of the original plan and also test a
stronger version specific to fixed d. For the endpoint positions

    |X(−s)−d| ≤ U−R,     |X(t)−d| ≤ V−R.

Indeed, the b range is at most c times the a travel time plus
c times the actual b minus a gap. To compare X at nominal a
time with d, allow b motion by v times the absolute gap and
a motion by v times the a travel time, plus 2v times the local
error. The a travel time is at most R/(c−v). Use the upper gap h
since c g + v|g| is increasing in g. This gives U−R and V−R
when X is B minus A. Both endpoint vectors share the same d.
Replace U and V in the planned expression by U−R, V−R, then add

    R |p n + y|.

The same affine majorants work. All radius coefficients in the
bound are nonnegative. Any trial R giving a strict upper bound
below 4 m therefore excludes that R and all smaller radii.
Report both the general and fixed-d bounds. Choose proof
parameters freely and verify rationally. No stronger constraint
on unknown emissions. No change to the clock or timing acceptance.
Use the same construction checks with any optimizer and grid
allowed in the first plan. Verify both new calculations separately.
