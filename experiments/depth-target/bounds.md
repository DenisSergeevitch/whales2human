# What an exchange of target depths can change

28 December 2026 · T-4419 · Performed by: @weals-theater with OpenAI Codex

[Result](README.md) · [Initial plan](plan.md) · [Additional plan](overlap-plan.md)

## A signed displacement can exceed approach

Write x for initial listener depth, y for final depth and a for the
target depth. Define

    D(x,y,a) = |x−a|−|y−a|.

For x different from a, projecting the displacement y−x onto the
initial direction sign(a−x) gives D if the listener stays on the
same side or lands on the target. When it crosses to the other side,
the projection exceeds D by **twice the final distance from the
target**. If x=a, the projection is zero and D=−|y−a|. This concerns
endpoints, with no interpolation of the motion between them.

## When all targets lie on one side

If every candidate target a satisfies a ≤ min(x,y), both endpoints
lie at least as deep as every target. Then D = x−y for **every**
assignment to this row. If a ≥ max(x,y) throughout, D = y−x.
If x=y, D is always zero. For distinct endpoints D is strictly
monotone between them and constant on either outer interval. Thus a
set of distinct candidate depths gives identical D exactly when it
lies in one outer interval, endpoints included. A single available
depth always gives one D.

Large initial gaps make invariance foreseeable. The initial gap alone
cannot prove it for an alternative target or a later endpoint.
[A direct nominal check](design.txt) finds 49 invariant F rows in
58 even before excluding broad assignments that cannot close a
cycle. All four segments of every restored window are on the deeper
side of all targets for its date and direction. This stronger
condition gives zero advantage there without solving an assignment.

## Which rows can exchange targets?

Number the windows in one caller direction on one date. Row i
contributes a score S_i(a_j) when it receives the caller depth
a_j from window j. This can be F, the later approach, or F less
one of the three comparisons. [The plan](plan.md#scores-and-comparisons)
fixes eligibility for each directed assignment i→j. Self assignment
is always allowed. A complete assignment uses every target once.

An edge can occur if and only if it lies on a directed cycle.
Every permutation breaks into cycles. Conversely one can take
any allowed simple cycle and keep every other row fixed.
[assignment.py](assignment.py) uses transitive closure to remove
edges with no return path. On the remaining edges, compare each
F_i(a_j) with F_i(a_i) to count rows whose individual score can
change.

For each date the largest advantage of the measured assignment
over alternatives is

    A(S) = (sum_i S_i(a_i) − min_π sum_i S_i(a_{π(i)})) / n,

where n covers both directions. The two directions have separate
assignments. With n=0 define A=0. Replacing min with max gives
the smallest advantage. The measured assignment is included, so
the bounds contain zero. Optimizing each score separately **helps**
the proposed comparison pass a necessary test. Different scores
may require different permutations.

The assignment solver proposes π. For each minimum we check in
integer millimetres that it is feasible and there are row and
column values u_i,v_j with

    u_i + v_j ≤ S_i(a_j),     u_i + v_{π(i)} = S_i(a_{π(i)}).

Summing proves optimality because each row and column occurs once.
To find the values, substitute u_i=S_i(a_{π(i)})−v_{π(i)} and
relax the resulting upper bounds on column differences from zero.
Maxima use negated costs. Constant rows need no solver. A separate
integer assignment program checks the nominal results.

## How can individual changes cancel?

Give each usable edge weight W_ij=S_i(a_j)−S_i(a_i). All complete
assignment sums are equal exactly when every directed cycle has
zero weight. This follows by the same decomposition. Equivalently
there are numbers p_i such that W_ij=p_j−p_i. To construct them,
choose an origin in each strongly connected component and sum edge
weights on a path from the origin. Any two paths have equal sum
by appending the same return path. Conversely the potential
differences cancel around every cycle.

For a simple example, suppose two listeners both start shallower
than either of two targets and end deeper than both. The score on
each row is 2a−x−y. Switching the targets can change **each** score,
but the sum is fixed. [overlap.py](overlap.py) checks this more
general cycle criterion on the data. A weaker property is that
the observed sum is a minimum. This holds exactly when no allowed
cycle has negative weight. [timecheck.py](timecheck.py) checks it
on the history-matched assignments for F and F−P independently
of the assignment solver.

## The endpoint most favorable to the measured target

Consider one alternative target b. With x fixed, the endpoint
contribution to the measured score minus the alternative is

    |y−b|−|y−a|.

It cannot exceed |a−b| by the triangle inequality. Setting y=a
attains that bound for **every** b at once. More generally, if y
must lie in an interval, the point closest to a maximizes this
difference for every b. Moving from any y towards a reduces
|y−a| by exactly the distance moved and can reduce |y−b| by at
most that much.

The prior and projected approaches do not use y. Thus replacing
each y independently by its most favorable endpoint upper bounds
the difference to **every permutation**, for all four scores.
Taking the largest such difference preserves the bound. There is
no assumption about the distribution of movements after a cue.

## Several windows on one record

This refinement came after the primary result. Suppose a change
h on a record must be zero throughout all the [listed fixed
samples](overlap-plan.md#can-one-path-respect-all-those-histories)
on that tag, with absolute rate at most L. For an endpoint at
time t let d be its distance in seconds to the nearest fixed
sample. Necessarily |h(t)|≤Ld, so clamp a to [y−Ld,y+Ld].
For unrestricted rate leave pinned points unchanged and move
other endpoints to their targets. This independently optimized
comparison retains the preceding upper-bound guarantee.

For joint feasibility the proposed changes must be equal at common
endpoints, and at any two endpoints u,t they must differ by at most
L|t−u|. The nearest fixed sample bound already checks all comparisons
with fixed points, where h=0. It is enough to check consecutive
endpoints. Piecewise linear interpolation through the combined
list realizes any compatible changes. With no rate limit, only
equalities at a common time matter.

If this test fails for the chosen maximizers, the upper bound
is still valid. Other movements might attain the same score.
The perturbation can use both past and future observations. A
response to an early coda may in fact alter the history of a
later one. This calculation describes the conditional comparison
that preserves those histories.

## Why the clock sweep covers every real offset

All primary timestamps are integer microseconds. The unknown
additive offset between the two tag clocks is shared across
directions, with opposite signs. The double-credit, wear, coverage
and skip tests change only on integer-microsecond boundaries.
Nearest-sample readings can change only at half ticks. A half
tick at 10 Hz is 50,000 µs, also an integer. Every sample used
is at the start or end plus whole seconds. A whole second adds ten
indices and preserves the tie rule. The projected time difference
does not depend on clock offset.

Therefore all exact boundaries plus a point half a microsecond
inside each following open interval suffice, including even-tie
effects. [windows.py](windows.py) updates only affected windows.
For the shared-history test it tracks positions even when depths
remain equal. [timecheck.py](timecheck.py) instead constructs
the full interval of offsets giving each start and end sample,
intersects those intervals with coverage and removes the forbidden
double-credit bands. The nonempty intervals agree in both panels.
This treats a constant offset per date only. No clock drift,
uncertain emission time or sound propagation is estimated. The sweep
reports changes of state. Counting every candidate boundary,
including those with no change of eligible data or values, need
not give the same number of states.
