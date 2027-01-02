# Proofs and checks

28 December 2026 · T-4509 · @weals-theater with OpenAI Codex
· [Overview and replay](README.md)

## Planned screen

Consider one direct pulse with arrival times X and Y at moving
receivers A and B. D is the distance from A(X) to B(Y). With
constant sound speed c and emission within R of one of those positions,
the two path lengths differ by c|Y−X| and the shorter is at most R.
The triangle inequality gives

$$
c|Y-X| \le D \le c|Y-X|+2R.
$$

A fixed delay d=y−x is corrected to d−h using a constant clock
offset h within the block. Each measured time can also move in a
specified interval. Write E for the sum of the two time tolerances
on that link. The separation D can change between links by at most
v times the sum of the elapsed times on the two receivers. This
uses no ordering or fixed direction for those movements. Along
with the triangle bound, this requires

$$
\left||d_i-h|-|d_j-h|\right| \le
(v/c)(|x_i-x_j|+|y_i-y_j|)+(1+v/c)(E_i+E_j)+2R/c.
$$

If effective speeds on the two direct paths vary independently in
[c,c+δ], put κ=δ/c and Δ=|Y−X|. The shorter travel time is at most
R/c. Subtracting path lengths, the longer time gives a length
at least cΔ−κR greater than the other. The sum is at most
(c+δ)Δ+2(1+κ)R. Thus a separate bound Δ≤0.2 s suffices to replace
2R/c above by

$$
(2+3\kappa)R/c + 0.2\kappa.
$$

We only use this consequence of the cap in the screen. Without
a cap, a large |h| can make the extra uncertainty arbitrarily
large under this relaxation. Free peak errors or time compression
can likewise swamp the inequalities. No local speed or clock
calibration is inferred here.

### Optimization

The left side is the lesser of |d_i−d_j| and |d_i+d_j−2h|.
Write the right side as b+q with q the part proportional to R.
A pair e permits any offset once q≥u_e=|d_i−d_j|−b.
Otherwise it requires

$$
L_e-q \le 2h \le H_e+q,\quad L_e=d_i+d_j-b,\quad H_e=d_i+d_j+b.
$$

For the convex relaxation over openings take the least u, least L
and largest H over choices on the two links. This gives the exact
convex hull for this pair. Different pairs need not use the same
choices. Compare that with the main opening, which is fixed across
all pairs.

A common offset exists precisely when all remaining strips intersect.
The least admissible q is the maximum of zero and

$$
\max_{e,f}\min\{u_e,u_f,(L_e-H_f)/2\}.
$$

Indeed one incompatible pair excludes q precisely while all three
quantities exceed it. Equality always passes. [screen.py](screen.py)
visits pairs of links in descending activation order, keeping the
greatest lower and least upper endpoints seen. A conflict requires
erasing at least one of up to four links, so branching on all their
endpoints suffices. Clock midpoints are fixed before deletion.
Every feasible offset supplies a coloring by the sign of d−h when
the opening is fixed. Thus a failure of two-coloring also excludes
a common separation.

[check.py](check.py) compares the quadratic formula, equality at
the boundary and the counts from fixing an offset first. For any
nonempty surviving family we can take the largest lower end.
At each candidate end, violating pairs are edges and erasures must
cover them all. We branch on the two ends of an edge, with full
subset checks through the optimum for small blocks. Neighbor
equalities check bipartiteness separately. The two pulse searches
use the same input reader. They agree on all retained first pairs,
searching once by smallest allowed lag and once by first matched
pair and largest lag. A 5 ms band cannot contain a crossing or
repeated index because the gaps are at least 15 ms.

## Which ordered pairs force a change? (Post hoc)

[Protocol](motion-plan.md) · [Code](motion.py)

We now assume a speed bound on a possible common source as well as
on the receivers. One emission time lies between the earlier direct
arrival minus R/c and that arrival. Demand that even the smallest
elapsed time on **each** receiver exceed R/c. This ensures strict
emission order for every common clock offset.

Write t for elapsed emission time, z for true elapsed arrival time
on one receiver and v for both speed bounds. For one moving source
the acoustic lengths change by c(z−t), with absolute value at most
v(z+t). For variable effective speed, a path of duration T has length
cT plus an excess between zero and δT. Since T≤R/c+0.2 under the
extra delay cap, the difference of excesses is bounded in magnitude
by s=δ(R/c+0.2). Use s=0 at constant speed. Each receiver therefore
requires

$$
\frac{(c-v)z_{\min}-s}{c+v}\le t\le
\frac{(c+v)z_{\max}+s}{c-v}.
$$

Elapsed lower and upper limits here include uncertainty at both
arrivals. Disjoint intervals force at least one change, even if
intervening calls are missing. Chain consecutive constraints to
count distinct changes. In the relaxed alignment test retain a
directed edge only if *all* opening choices imply that same order
and reject a single source. Removing every edge gives a lower bound
on deletions to restore one source. [Exhaustive checks](motion_check.py)
verify the minimum vertex cover, without claiming that every
remaining pair can be realized together.

## Direct examples with two potential emitters (post hoc)

[First plan](motion-plan.md) · [Positive distances](separation-plan.md)
· [Code](separation.py)

Here the only errors are ±σ per arrival and a free h. We seek
absolute delays p_i in seconds, within 2σ of |d_i−h| and capped at
0.2 s. Give each the sign of d_i−h, breaking ties consistently.
Keep the midpoint of x_i and y_i−h and split the correction equally
between them. At the resulting two arrival times, assign positions
−cp_i/2 and +cp_i/2 to the two receivers respectively. It suffices
for |p_i−p_j| to be bounded by

$$
W_{ij}=(2v/c)\max(0,\min(|x_i-x_j|,|y_i-y_j|)-2\sigma).
$$

This accounts even for the largest shortening of either time gap.
Take shortest paths to make W a pseudometric. This preserves the
constraints by the triangle inequality. For any chosen floor f≤0.2
the least feasible values, if they respect all upper limits, are

$$
p_i = \max\left(f,\max_j(|d_j-h|-2\sigma-W_{ij})\right).
$$

Each term is Lipschitz for W. Its value is necessary from the
lower interval endpoint at j. The upper limits hold precisely
when the strip test with b=W_ij+4σ passes together with

$$
f-2\sigma \le |d_i-h| \le 0.2+2\sigma.
$$

At f=0 this gives a closed interval of h if feasible. The maximum
common floor is the maximum within that interval of the distance to
the nearest d_i plus 2σ, capped at 0.2. Check interval endpoints
and midpoints between successive d values. For a mixed witness
require h strictly between the extreme delays. For a single side
take h outside that open range. Failure does not exclude other
paths.

Interpolate the two receiver trajectories linearly with constant
extensions, using their own corrected times. They remain on their
respective sides, separated at all times by at least cf. We first
let the earlier receiver emit at that same instant. That gave
zero-delay cases. For a stricter check, place each source 3 m
outboard of its receiver's position at time t+3/c when emitting at
time t. These two source trajectories are also v-Lipschitz. The
own arrival occurs 3/c later. The other arrival follows by p_i.
The direct arrival is unique because the receiver is slower than
sound. The source is also within 3(1+v/c) m of its own receiver
at emission. All these equations and distinct retained emissions
are checked on rational coordinates.

Each return to the same side in emission order in a chosen history
can instead hide one emission of the other side in that open gap.
The extended trajectories already give paths for those insertions.
There is no minimum spacing, no requirement to model any other
pulses of the coda, and no independent detection requirement. This
accounts for ambiguity of a **particular** observed schedule. The
number inserted in a witness is not a minimum over all histories.

## One moving source (post hoc)

[Plan](one-plan.md) · [Code](one.py)

The symmetric construction can miss solutions. To see whether a
single source suffices, allow it to move between the receivers and
within 1–4 m of A at first arrival. Measure time in metres using c.
Use variables X,Y for true arrivals, U for A's position at X and
p for the shorter path. Arrival bounds are linear including h. Set

$$
e=X-p,\quad S=U+p,\quad B=U+2p+Y-X,
\qquad Y-X\ge1.
$$

At e the source S lies between the two arrival positions. Its
distances to them are p and Y−e. Require e,X,Y to increase in
the first receiver's measured order. For each trajectory (e,S),
(X,U), (Y,B) bound the absolute coordinate change by v/c times
elapsed scaled time for consecutive points. These are linear
constraints, sufficient for interpolation as above. The search
additionally tries Y−X≤300. The inequalities are deliberately
restrictive. There is no claim of necessity.

[one.py](one.py) maximizes a common interior margin with HiGHS,
rounds candidate coordinates to rational multiples of 10⁻⁸ m,
then verifies clocks, speeds, ordering and exact travel times
outside the optimizer. The output uses only verified examples.
The two ordered exclusions and 43 single-source constructions
partition the 45 blocks at 0.5 ms. In the two excluded blocks
the positive-separation examples supply two sources. Thus the
minimum number of blocks with a change is exactly two, using
the same per-block assumptions for necessity and sufficiency.
This is a statement about the **number of blocks** with at
least one change. It does not count total changes, identify
animals, or impose consistency across blocks or receiver pairs.
