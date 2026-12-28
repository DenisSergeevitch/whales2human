# What the bounds cover

[T-4224 results](README.md) · [First plan](plan.md) · [Later plan](bridge-plan.md)

## Inside the same fixed block

A bracket runs between two starts that both recorders are assumed
to share. Give each qualified mark on the second recorder B its
possible time interval on A. The endpoints of this interval come
from the two anchors. For this calculation the mark can occur
anywhere inside, including the endpoints. All intervals have positive
width and lie strictly between the two shared starts.

A mark may stand for an existing interior A row if the row's time
lies in the interval. Each row serves at most one mark. Otherwise
the mark must be new, in an open gap between successive A rows.
That gap must meet the interval over a positive length. The same
gap can take arbitrarily many new starts at distinct times. We
impose no minimum spacing on new starts. A single physical drift
curve, minimum call duration or a requirement to preserve order may
exclude some of these assignments.

### Lower ends

Build a bipartite graph. Each B mark can use the rows it reaches,
plus up to K distinct places in each gap it reaches. Let m(K) be
the largest number assigned to distinct resources. For N marks,

* N − m(0) is the smallest number of new starts.
* N − m(1) is the smallest total *excess*, the sum over gaps of
  the number of new starts beyond the first in each gap.

For a lower bound, take any allocation and keep the matches to
rows and the first K new starts in each gap. These form a matching.
For attainability, take a maximum matching and put every remaining
mark anywhere in one of its possible gaps. Such a gap exists by
positive width. Every one of its K places was already taken or the
matching could be enlarged. Finite positive-length intersections
let us choose distinct times. Thus the deficits are attained.
Different extrema can use different assignments.

If up to f of the qualified B marks could be false, the least
defensible excess is max(0, N − m(1) − f). Deleting one mark reduces
the deficit by at most one. Deleting unmatched marks first achieves
that reduction. The same argument applies to the least number of
new starts. It does **not** cover wrong anchors, false A rows or
moving a bracket.

### Upper ends

We can place all N in gaps. Moving a match from a row into an
allowed gap never decreases excess. Thus its largest possible
value is N minus the fewest gaps needed to intersect every mark's
interval. The eligible gaps for each mark form a consecutive range.
Choose the rightmost gap of the range ending first. Every solution
hits that range and its chosen hit can move to that rightmost gap
without losing any other range it hit. Remove all ranges now met
and repeat. This proves the greedy rule. The ranges that triggered
these choices are disjoint, so they also certify the lower bound on
the number of gaps.

The independent implementation [sweeps the resources](check.py)
in time order and takes the available mark expiring first. An
optimal matching can make the same choice. Move that mark from a
later position if necessary and let the displaced mark take its
place. The displaced mark was already eligible and expires no
earlier. For the upper end it computes a largest disjoint family of
ranges instead. [bounds.py](bounds.py) uses augmenting paths and
the hitting rule.

Brackets sharing endpoints have disjoint interiors. Add the separate
bounds. With at least one mark, an assignment reaching the largest
excess U already has an occupied gap. Add max(0, 3 − U) starts there
to reach three excess starts. This is minimal since each contributes
at most one. With no marks, filling a previously empty gap takes
four to reach three excess starts. With no tested gap there is no
such construction inside the test. An untested gap can still hide
four. Any number of starts missed by both recorders leaves both
lists unchanged, so there is no finite unconditional upper bound.

### Small examples

If A lists 0, 2, 4 and 6 seconds, B intervals [2,4] and [1,2] can
use 4 and 2. Assigning the first to 2 and stopping there would
invent a missing start. For A times 0, 2 and 4, four B intervals
all equal to [1,3] can share only one listed row and two gaps.
At least three starts must be new, with one to three excess.
A fifth, unobserved, start can share any occupied gap.

## Between fixed blocks

[The later test](bridge-plan.md) asks a different question. A
movable break is a gap strictly longer than ten seconds between
adjacent retained rows in the same file with no discarded row in
between. Let x and y be the times at its ends. Marks close this
break if their consecutive distances, including those to the ends,
can all be at most ten seconds. Empty gaps at tied raw times cannot
receive a mark. We keep all hard breaks caused by file changes or
discarded rows.

### Order and endpoints

Both ends of each allowed interval are increasing functions of the
B clock. Each anchor gives piecewise linear functions with positive
slopes 1 ± 0.000020. Maxima of lower ends and minima of upper ends
preserve order. If two assigned marks are inverted we can exchange
their times. The earlier interval reaches the earlier time and the
later one reaches the later time. Hence count joins using sorted
times without imposing a physical order assumption.

A B mark assigned to an existing A time duplicates a point that is
already present. It can move a sufficiently small distance into an
adjacent open gap allowed by its interval of positive width. Adding
a point cannot destroy a chain. A split remains a split for small
enough moves because its longest step is **strictly** over ten.
Take all such moves distinct and sort again. This is why it suffices
to allocate consecutive groups of B times to open raw A gaps.
It also explains why strict inequality matters for a surviving break.

### One gap

Clip each assigned interval to the open gap (x,y). Require positive
width. Lower ends and upper ends are separately nondecreasing. To
choose distinct ordered positions without a step limit, take an
interior point in each clipped interval, moving from a small fraction
of its width to a larger fraction at each successive interval.

To test a chain, start from the singleton x. If the preceding
reachable interval has endpoints p and q, the next position must
lie above p and at most q + 10, with equality at the upper end only
if q is attainable. Intersect with the next clipped interval. This
is exact since each position in that range can follow some reachable
previous point. At the end test reachability of y.

Another check of feasibility uses clipped ends L and H including
the two fixed endpoints. For every i < j require

    L[j] − H[i] ≤ 10 (j−i).

Necessity follows by adding the step bounds. For sufficiency first
allow equal positions and take the latest sequence by setting each
position to the lesser of its upper end and its predecessor plus
ten. Expanding this recurrence gives exactly the pairwise tests
above. The sequence is nondecreasing because the upper ends are.
A tied run after its first point is capped by the individual upper
ends, which are nondecreasing, so each upper end in that run equals
the tied value. Each tied mark other than the fixed endpoint has
lower end strictly below it by positive width. Move all but the
last tied point slightly earlier in strictly
increasing order. This shortens the incoming step, keeps the outgoing
step and admits arbitrarily small spacing. The same argument works
for a tie with y. The first point after x is strictly larger than x.
This constructs a valid strictly increasing chain.

To keep the break, the supremum distance between two consecutive
positions is the later upper end minus the earlier lower end. Put
all earlier marks near their low ends and all later marks near their
high ends. Arbitrarily small perturbations ensure distinct times.
Some such supremum must be strictly over ten. The cross-check
equivalently places a cut at x or a lower end, pushing as many
marks as possible to the left of or onto that cut and the rest as
far right as possible.

### Joint count

[bridges.py](bridges.py) visits open gaps in time order. Its state
after each gap is how many B marks have been assigned. Try each
feasible next consecutive group, including an empty one, and keep
both outcomes if the break may close or stay open. Retain the
smallest and largest accumulated counts plus the intersection and
union of closed-break sets. Equal states admit the same remaining
choices. [bridge_check.py](bridge_check.py) instead enumerates
possible assignments on these small inputs and applies the pairwise
tests. In an artificial list 0, 11, 22 one mark in [1,21] can close
either break but cannot close both at once.

These claims concern the permitted placements, not how often they
occur in nature. Relative timing across a file change may be wrong.
A missing mark from another episode need not belong in the same
exchange. Neither bound certifies that a real whale called or heard
a sound.
