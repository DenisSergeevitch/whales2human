# Clock bounds from two lists

[T-4234 results](README.md) · [First plan](plan.md) ·
[Later test of jumps](jump-plan.md)

## Which clocks can fit?

Let a shared start appear at a on recorder A and t on recorder B.
Record its offset r = a − t. Use exact seconds. The observation
rule is r = D(t) + e with |e| ≤ p. D is an unknown relative clock,
allowed to drift at most d seconds per second and to jump by at most
s at each change of B recording file. We fix d = 1/50000. The
allowance p includes differential path time and marking error.
File changes refer to successive runs of REC on the full sorted B
list. No step within a run is allowed.

For observations i and j, let n(i,j) count file changes between
them. The maximum movement of the clock is

    w(i,j) = d |t_i − t_j| + s n(i,j).

The model fits precisely when **all** pairs satisfy

    |r_i − r_j| ≤ 2p + w(i,j).

Necessity follows by subtracting observations. For sufficiency take

    D(t) = max_i {r_i − p − w(i,t)}.

At every observed time it is at least that observation's lower
bound and, by the pair inequalities, at most its upper bound. Each
term changes by at most w, so does their maximum by the triangle
inequality. Between observations one may distribute a permitted
net change across the intervening drift and jump allowances. If
s is unrestricted, apply the construction within each file run
separately. This proof assumes the chronological ordering of B
timestamps and file runs used to count changes. It places no
extra physical bound on source motion or relative propagation.

The least nonnegative p is half the largest positive part of
|r_i − r_j| − w(i,j), or zero if none. At fixed p first check the
pairs in the same file run. No jump helps those. For the other
pairs divide the positive part of |r_i − r_j| − 2p − d |t_i−t_j|
by n(i,j). The largest value is the least feasible s.

Consecutive pair checks alone can fail. Three artificial observations
100 seconds apart with offsets 0, 0.3 and 0.6 pass both neighboring
comparisons at p = 0.2 with no jumps. The ends differ by 0.6
against an allowance of 0.404. With one file change between each
pair of neighbors, at least 0.098 s per change is required.

## A point and a decision

At a target time t the possible A time z with a fresh error up to
p is exactly the intersection of

    [t + r_i − 2p − w(i,t), t + r_i + 2p + w(i,t)].

For any proposed z inside it, the target with offset z−t satisfies
all pair inequalities. Apply the same proof with that observation
added. The projection is exact for **one** target. Separate point
projections cannot be combined into an arbitrary joint trajectory.
With unrestricted steps and no anchor in the target run it is
unbounded.

Take A times x and y separated by more than ten seconds. A new
mark directly closes the break if its time z lies in the closed
interval [y−10, x+10]. To force that outcome the whole projection
must lie in this interval. Let L_i and U_i be each observation's
lower and upper ends above at s = 0. The left requirement is

    max_i {L_i − s n(i,t)} ≥ y − 10.

At least one term must suffice. Each with positive n gives a bound
s ≤ (L_i − y + 10)/n. A term with n = 0 that already suffices
allows every s. Take the largest such bound. Similarly the right
requirement gives the largest of (x + 10 − U_i)/n with the analogous
constant case. Take the lesser of the two answers and intersect
with the feasible nonnegative s range. Different anchors can
determine the two ends. Equality protects the decision.

[clockmath.py](clockmath.py) checks this projection independently by
propagating feasible intervals from each end. Between successive
observations expand by the allowed drift and jumps and intersect
with [r_i−p,r_i+p]. At the target intersect the two propagated
intervals and add the target error. The past and future can use
independent paths conditional on the same D(t).

## The number, direction and total size of steps

The following argument is for the [additional test](jump-plan.md).
Require that the anchors admit a no-jump fit and that the target
file run has **no anchor**. We allow unrestricted jumps only at
file changes. Set

    a = y − 10 − t + p
    b = x + 10 − t − p.

Assume a ≤ b. An offset u = D(t) protects the direct join against
any mark error precisely when u is in [a,b]. To fail, u must be
strictly below a or strictly above b.

Using only anchors earlier than the target file, form the range
I of possible u without jumps. Intersect the intervals

    [r_i − p − d |t−t_i|, r_i + p + d |t−t_i|].

Use only later anchors to form J in the same way. An empty side
gives the entire line. The ranges have a common point by the
no-jump fit. A fixed target offset u has exact minimum total
absolute jump size

    distance(u,I) + distance(u,J).

Indeed the absolute steps on each side must cover at least its
distance. This follows by adding that budget to each interval
radius on that side. For attainability take the closest offset to
u in each range. Reach each by a no-jump trajectory using the
appropriate one-sided anchors. Add a single step just before
the target file from the earlier trajectory and a single step
back to the later trajectory at its end. These shifts only need
to operate between that file's edges and the target. There are
no anchors there. Each half still has the same permitted drift.
An empty side needs no step.

Thus the least number of steps for a given u is the number of
ranges excluding it. For early failure count ranges with lower
end at least a. For late failure count ranges with upper end at
most b. Choose the smaller number. Early failure is possible
using only nonnegative steps if the lower end of I is strictly
below a. Late failure in this direction requires the upper end of
J strictly above b. These conditions are also sufficient. Choose
u on the permissive side, moving it toward the common part of
I and J as far as the strict inequality permits. For nonpositive
steps exchange I and J. This concerns the sign of **jumps**.
Drift may have either sign.

When the continuous model already forces the direct join, the
infimum for early failure is the sum of the positive parts of the
two lower ends minus a, taken separately. For late failure use
the positive parts of b minus the respective upper ends. These
are limiting values at the boundary, since failure is strict.
In the observed case both sides bind, so each infimum requires
two opposite steps. [jumps.py](jumps.py) verifies the one-step
result by trying each location. For the single-direction check
it propagates intervals with an unbounded extension in only the
allowed direction. It verifies the concrete failure examples
by subtracting their cumulative steps, inserting the prescribed
offset as an exact constraint and checking the resulting continuous
clock.

The maximum size per step and the total size are different
constraints. The first can distribute a displacement across
several file changes. The second charges the full amount whether
it came in one step or several. Neither calculation says that the
hardware actually moved by those amounts.

## What remains invisible

Even perfect agreement of all available timestamps cannot bound
the number of emissions missed by both tables. In a model with no
minimum spacing or positive detection guarantee, insert any finite
number of distinct unrecorded starts in an open interval outside
the common detection spans and let both lists omit them. This
changes neither a clock constraint nor an observed count. The
same construction works inside an apparently empty part of the
spans. Recording effort and independent calibration would be
additional observations.
