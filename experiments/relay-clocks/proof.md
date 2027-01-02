# Clocks, shared arrivals and a possible relay

T-4411 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Result and assumptions](README.md) · [Plan](plan.md) ·
[Post hoc checks](margins-plan.md)

## A finite test for a whole chain

Use time units for distance. The anchors are the nominal positions at
all marks, including separately sampled positions of one instrument.
Their mutual distances d form a finite metric. Co-located points may
be identified. Rounding each travel time up to an integer preserves
the triangle inequality and weakens the exclusion. A source may be
any added point in a common metric. There is no range cap. Allow
nonnegative distances including zero, identifying points at zero
distance. This includes many networks with no realistic ocean path.

For each retained observation i of pulse p let [L_i,U_i] be the
interval on the local clock before subtracting its unknown offset
b_i. Observations from one instrument share an offset. Let A_p(x)
be the predicted direct arrival at an anchor x, emission time E_p
plus distance to the source point. For any x,y,

    |A_p(x) − A_p(y)| ≤ d(x,y).

Suppose a directed acyclic graph specifies proposed responses.
An edge p→q requires E_q−E_p to cover the source separation plus
a stipulated time R≥0. Then A_q(x)≥A_p(x)+R at **every** anchor.
For each directed path from p to q add the required times, and let
w(p,q) be their maximum over paths. Include w(p,p)=0. Leave
unconnected comparisons absent. The consequent clock tests for
marks i of p and j of q are

    b_j − b_i ≤ U_j − L_i + d(i,j) − w(p,q).          (1)

Here i,j in d mean the respective anchor positions. Include all
pairs within each pulse. Necessity follows by comparing arrivals at
one position and then using the distance to the other position.

**Sufficiency.** Suppose the offsets satisfy all these inequalities.
At each anchor x set

    A_q(x) = max over connected p and marks i of p
             [ L_i − b_i + w(p,q) − d(i,x) ].         (2)

Every pulse has at least one mark. A maximum of functions with changes
bounded by d obeys the same bound. The self term ensures the lower
limit at each assigned mark. Equation (1) ensures its upper limit.
Extending a path along an edge proves A_q(x)≥A_p(x)+R for that edge.

Take emission times increasing in a topological ordering with gaps
large enough that each edge has δ=E_q−E_p≥R and

    R ≤ A_q(x)−A_p(x) ≤ 2δ−R

at every anchor. There are finitely many inequalities. Decrease all
emission times together enough that each profile f_p=A_p−E_p is
nonnegative and f_p(x)+f_p(y)≥d(x,y). For instance make all values
at least the diameter of the anchor set. Treat each profile as a
vector indexed by anchors. Give anchor x the vector d(x,·), and use
the maximum absolute coordinate difference as distance.

* Two anchors have their original distance by the triangle inequality
  and equality in the coordinate of either anchor.
* The distance from p to x is f_p(x). Indeed both inequalities
  f_p(y)−d(x,y)≤f_p(x) and d(x,y)−f_p(y)≤f_p(x) hold, with equality
  in the first at y=x.
* The distance between p and q on each edge is at most δ−R
  by the displayed bounds.

Thus one metric and one set of emission times realize every required
edge. The construction also works for a single proposed response
while other pulses remain unrelated. It generalizes the pair test
in [#4276](https://github.com/DenisSergeevitch/whales2human/pull/4276).

## Why a pair of checks can fail

At one stationary instrument, consider three arrival intervals
[2,2], [1,3], [1,1] with R=0. Either adjacent response works.
Together they would require a time at least 2 and at most 1 for
the middle arrival. Omitting the path X→Z from (1) loses that
contradiction. The intervals are artificial.

Even when the separate fits never share an instrument between
adjacent pulses, offsets can conflict. Put two instruments a unit
apart. Observe X at clock A reading 4, Y at B reading 4 and Z at A
reading 1, all exact. The first arrow gives b_B−b_A≤1, the second
b_B−b_A≥2. Each arrow alone is feasible in a three-pulse model.
When a mark can be left out, the two checks might also require
different removals.

## Could two rows share a moving source?

This is a **separate** test with no response requirements.
In a given emission order let δ≥0 be the time between p and q.
Travel-time distance at most βδ between the sources, β=v/c<1,
requires

    (1−β)δ ≤ A_q(x)−A_p(x) ≤ (1+β)δ.

Apply (1) with w(p,q)=(1−β)δ and w(q,p)=−(1+β)δ, retaining
within-pulse terms and any independent third pulse. The two
opposite edges sum to −2βδ≤0. Thus there is no gain in repeating
them and (2) still gives both inequalities. Set E_q−E_p=δ and
again shift all E early enough. The same vector construction
bounds the source displacement by βδ. A straight line between
the vectors even gives a continuous interpolation obeying the
speed cap in this metric. When δ=0 the positions coincide. Test
both orders. If any two pulses of the three can share a source,
the remaining pulse can use a second source.

## Unknown clocks

For fixed δ represent (1) by directed edges from one instrument
to another with the right sides as weights. A consistent choice
of offsets exists exactly when every directed cycle has nonnegative
sum. Necessity follows by addition. For sufficiency add a starting
node with zero edges to every instrument and use shortest distances
from it as offsets. Removing repeated vertices shows it is enough
to check simple cycles, including loops. For known zero offsets test
every edge itself. A clock range could be represented by edges to
and from a reference node.

With four instruments there are 20 simple directed cycles of length
two to four, plus loops. For motion write δ=14691x in microseconds
so each constraint has integer coefficients in x. Each cycle gives
a lower bound, an upper bound or a constant test. [relay.py](relay.py)
starts at the least nonnegative value admitted by loops. At this
value, keep the lightest edge for each clock pair. A negative cycle
whose slope is not positive rejects all remaining x. Otherwise its
root raises the lower bound. If several lower bounds are obtained
take the largest. Repeat, recomputing the lightest edges. There are
only finitely many choices of edges and cycles, and each strict
increase disposes of a lower bound. A successful value satisfies
all cycles, including parallel alternatives. The procedure uses
integer comparisons, with no speed or time grid.

## Margins for timing errors

These refinements were made after the primary counts.
Widen all local intervals by an additional ε on each side.
Each edge in (1) gains 2ε. For a fixed relay and set of omissions
the least ε is the maximum of zero and −weight/(2k) over simple
clock cycles of k edges. Minimize over omission sets. Here the
initial weights are integer microseconds and k≤4, so multiples
of 1/24 µs include every possible boundary.

For two pulses retaining three of four receivers each, at least
two instruments are shared. Take a possible pair of shared
instruments. Let a be the larger and b the smaller of the lower
and upper gap endpoints respectively, after allowing movement
of the receiving instrument. The endpoints at one receiver are

    L_later−U_earlier−d,        U_later−L_earlier+d,

with d between its two nominal positions. The common emission gap
must satisfy

    max(0,a−2ε)/(1+β) ≤ δ ≤ (b+2ε)/(1−β).

With p=1−β and q=1+β the least extra ε for this inequality is

    max(0, −b/2, (pa−qb)/(2(p+q))).

Minimize over the two common instruments, rows and orders. This
is a **lower bound** on the full tolerance. On the 36 cases it
is attained. [certificates.py](certificates.py) checks that no two
station intervals have a positive overlap at the boundary, and
that some full set of retained marks gives a realization there
even at zero offsets. Every smaller ε would shrink both intervals
strictly at their upper ends.

## Why sorting can restore a relay

Suppose each of m emissions has one exactly timed arrival at each
of several fixed instruments, with some matching consistent with
a common metric. Sort the local lists. The k-th smallest of the m
functions A_p(x) changes by at most d(x,y) from x to y. Indeed the
k functions below or equal to that value at x are still no higher
than that value plus d(x,y) at y. Reverse x,y for the other bound.
The sorted functions fit the sorted observations and are ordered
at **all** anchors. The emission-time construction above gives
a possible immediate chain in this new matching. It need not use
the original sources.

This extends to moving receivers when each instrument's true
local arrival gaps are at least the travel times between the
corresponding positions. At its k-th arrival at x, each earlier
pulse has predicted arrival at x no later than the current time
by the distance inequality. Every later pulse has predicted
arrival there no earlier than the current time. Thus the k-th
order statistic has exactly the required value at this particular
position, even though the other observations were elsewhere.
Equalities cause no problem.

On this panel a direct example gives a consistent initial matching.
At ±1 ms per mark and zero offsets, a separation of at least
2000 µs plus the rounded travel time guarantees the sorting
condition regardless of errors in that example. The other cases
were checked directly with (2) under the sorted assignments.
This argument is conditional on unrestricted metric extensions.
Order statistics need not be arrival surfaces of point sources
under straight propagation in three dimensions.
