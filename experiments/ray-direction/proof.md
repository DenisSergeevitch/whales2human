# Why an impossible direction rules out a fit

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

A solution follows a chain of increasingly generous tests. It suffices
to break the chain once, provided every possible alternative breaks
somewhere. The [first plan](plan.md) fixes the choices. [T-4006](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs)
supplies the duration and affine tests. The new part starts with an
assignment that passed both.

## From moving sources to fixed virtual stations

Use positive depth down. Mirror the receiver in the flat surface for
a reflected path. At a given station the direct and image points then
have the same x,y and opposite depths. The triangle inequality bounds
the image excess by twice the receiver depth, and the excess is
nonnegative for a submerged source. This last assertion applies to
**nominal ranges from the same point**, after the motion and time
uncertainties below. It need not hold for the two picked marks.

Suppose two emission times T and T+Δ with Δ ≥ 0 supply eight
arrivals. The second point is within vΔ of the first point X. Any
allowed station perturbation moves its mirror by the same amount.
At either pulse the direct or reflected range thus differs from
the nominal range to X by at most the station allowance, plus vΔ
for the second pulse. Add timing error in metres to get the W and
vΔ in the [plan](plan.md#baseline-and-motion). These bounds make
no assumption that the first mark at one buoy corresponds to the
first mark at any other buoy.

If only one emission contributes marks, keep just that pulse and use
zero spacing. Otherwise even the largest spacing is bounded by the
span of all picks, nominal array diameter, twice the largest W and
vΔ, by applying the same triangle inequality to one pick per pulse.
A local gap larger than the maximum same-pulse allowance forces both
pulses to occur there. Its absolute duration differs from Δ by at most
(2h + 2W + vΔ)/c. Intersect the resulting intervals as specified.
This proves coverage by the spacing bins, including ties on a bin edge.

Any feasible assignment therefore gives one nominal interval per
active ray i with virtual receiver p_i. Merge repeated observations
of the same ray by intersection. With R_i = |X−p_i|,

    L_i ≤ R_i + cT ≤ U_i.

The [old affine test](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/sync.py)
uses triangle bounds and a linear dependence among four horizontal
station coordinates to constrain squared ranges and depth. It can
leave room for the distance to the source even if the required
horizontal displacement alone exceeds that distance.

## A four-station example by hand

Use common depth 1, horizontal positions (0,0), (130,0), (0,130)
and (−130,0). Choose length units freely. At these **direct** stations
require arrival times multiplied by c to be 0, 90, 103 and −80 relative
to the first arrival. Pairwise differences do fit the station
separations. All range differences agree with the affine test.

Let R be the first range and (x,y) the horizontal displacement.
Subtract the first squared distance equation from the other three.

    260x   = 16900 − 90²  − 180R
    260y   = 16900 − 103² − 206R
    −260x  = 16900 − 80²  + 160R.

The first and last give R = 965. Then 260x = −164900 and
260y = −192499. But 164900² + 192499² > (260 × 965)².
There is no physical depth that can reduce the horizontal distance.
This example was constructed after scoring to illustrate the test.

## Eliminate inverse range

Take j with shortest nominal range. Its arrival belongs to
[L_j,min U_i]. For the closed piece [l,u] containing that arrival,

    a_i = max(0,L_i−u) ≤ R_i−R_j ≤ U_i−l = b_i.

If a_i exceeds |p_i−p_j| the triangle inequality fails. When all
the station distances from j fit these intervals keep the possibility
R_j = 0 conservatively, even for an image pivot. For R_j positive
write d = p_i−p_j, w = (X−p_j)/R_j and t = 1/R_j.
Both endpoints of [R_j+a_i,R_j+b_i] are nonnegative. Squaring the
lower bound and expanding the distance gives

    R_j² + 2R_j a_i + a_i² ≤ R_j² − 2R_j d·w + |d|².

The upper bound follows with b_i and the opposite inequality.
Divide by R_j. Nonnegative source depth becomes
w_depth + depth_j t ≥ 0. Keep t = 0 as an outer limit.
Every condition now has the form

    n·w + e t ≤ f,             |w|² = 1.

Retain rows with e = 0. For each lower row with e negative and
upper row with e′ positive multiply by e′ and −e respectively, then
add to remove t. Thus every finite solution has a unit direction
in a convex polytope. Unbounded distance needs no guessed cutoff.
Piecewise differencing, motion allowances and the t = 0 limit may
admit false positives. Even exact sphere intersection would only
pass a necessary condition.

## Two exact rejection checks

[direction.py](direction.py) covers the cube by boxes. Coordinates
are real with grid endpoints. The minimum linear contribution of a
box is obtained at a corner. Holding all other contributions at their
minima gives a bound for one coordinate. Round a lower bound down and
an upper bound up. Similarly the minimum squared norm is the sum of
the nearest squared coordinates to zero and the maximum is the sum of
the farthest. Bound each absolute coordinate by the square root of
one minus the other two minima, rounded up. Every retained solution
remains in at least one child after a split. The split budget affects
only missed rejections. All operations use integers, with distances
in tenths of a micrometre and then a factor of four for quarter bins.

[independent.py](independent.py) computes the halfspaces again with
the opposite sign convention. It clips the cube one plane at a time
using integer homogeneous coordinates. Old vertices on the retained
side survive. A new vertex can only lie where an edge crosses that
plane. Its endpoints share at least two active boundary planes.
This holds for a segment or a polygon in three dimensions as well,
counting the planes that contain the whole set. Equal planes and
their reversed copies count just once. Intersect all qualifying
segments and retain the common active planes and the cutting plane.

An empty list excludes the assignment for that pivot piece. A convex
function attains its maximum over a polytope at some vertex. If all
vertices are strictly inside the sphere there is no intersection.
If all vertices are outside the unit ball, check the minimum as well.
The closest point to the origin must be the origin, the orthogonal
projection onto a containing face, the closest point of an edge, or
a vertex. Check each plane including the cube, and all vertex pairs
to cover edges. Use exact comparisons and accept tangency. The
continuous norm takes all intermediate values on a segment. Thus
the cross-check addresses the relaxed sphere test directly. Both
checks share the prior interval enumeration and input tables.

## Positive constructions

[fits.py](fits.py) uses the [fit plan](fit-plan.md) with an analytic
Jacobian for the numerical proposal. As implementation details, the derivative of a norm at zero
is assigned zero. In computing the derivative only, the denominator
is floored at 10⁻¹² m. A hinge at its boundary gets zero slope.
No numerical tolerance decides acceptance. Restore the individual
station positions at each mark before the common correction.
Use integer positions in mm and µs for all emission times.
For a corrected distance D in mm and time from emission to mark q
in µs, require q ≥ −1000 and

    [14691 max(0,q−1000)]² ≤ 10⁸ D² ≤ [14691 (q+1000)]².

For displacement d in mm and spacing Δ in µs require
10⁶ |d|² ≤ 100 Δ². Verify the depths, shift lengths and two distinct
codes at each station. A second calculation reflects the source
instead of the receiver and checks direct decimal travel times in
original table order. Only an explicit fit establishes possibility.
