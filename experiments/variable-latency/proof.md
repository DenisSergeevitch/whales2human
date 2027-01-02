# A rate bound from a chain of individually compatible observations

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study and results](README.md) · [Plan](plan.md) · [Uncertain predictor](uncertainty-plan.md)

## 1. Which latencies survive one pair?

Take the recording and delay rule in [the plan](plan.md).
Here d and D are recorded differences between the two first
and the two second clicks respectively, with B minus A in both.
True differences h and H lie in [d − 2e, d + 2e] and
[D − 2e, D + 2e]. The two intervals are independently attainable
because they involve disjoint timestamp pairs. The clearance
requirement makes the within-row first intervals positive and
keeps B's start between A's two clicks for every perturbation.

Let X be A's true first interval and t the latency after its end.
A pending B schedule needs an interval at least X − h + t.
When h > t and the interval was initially shorter than X,
half adjustment makes the observed interval at least
X − (h − t)/2. This lower bound is attainable. Every value up
to X is obtained by varying the fraction toward X, and larger
values need no adjustment. Earlier emissions are untouched.
When h ≤ t a pending interval already reaches X, so no additional
restriction arises. Equivalently, for a given h and H, compatibility
is exactly

    H < t    or    2H − h ≥ t.

The first alternative is the already emitted case. At equality
H = t the pending rule applies. Allowing all timestamp shifts
with **recorded** d as covariate gives

    t ≤ a = 2D − d + 6e    or    t > c = D − 2e.

For a **true** lag h = d − 2e + z use t ≤ a − z or t > c,
with 0 ≤ z ≤ 4e. The common translation −2e cancels in
distances. A row permitting all t in [0,T] at z = 0 imposes
nothing on either model and may be discarded, with T = 50 ms.
The records in [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246)
do not share marks within a deployment. We allow independent
errors even between repeated views. These assumptions matter.

## 2. A sharp test at fixed predictor locations

At input x_i choose either a low value t_i ≤ a_i or a high
value t_i > c_i, always in [0,T]. For now x_i = d_i. For a fixed
allocation of lows and highs, assume all lows have a_i ≥ 0 and
all highs have c_i < T. A function of Lipschitz constant at most L
exists exactly if for **each** high i and low j

    c_i − a_j < L |x_i − x_j|.                         (1)

Necessity follows from t_i − t_j > c_i − a_j. For sufficiency
choose ε > 0 smaller than all positive slacks in (1) and all
T − c_i among highs. On the whole line set

    t(x) = max(0, max over highs i of c_i + ε − L |x − x_i|).

Take zero if there are no highs. Each cone is L-Lipschitz and
bounded above by T, and so is the maximum. At highs it exceeds
the required c_i, at lows it respects every a_j. This uses the
standard [McShane extension idea](https://doi.org/10.1090/S0002-9904-1934-05978-0).
The rates below concern Lipschitz continuity. Kinks are permitted.

Draw an arrow i → j when (1) fails. A high i then forces j high.
Start with every a_i < 0 and follow the arrows. Reaching c_j ≥ T
proves impossibility. Otherwise use all reached vertices as highs
and the rest as lows. That partition satisfies (1). This proves
both directions and explains why the **shortest** contradictory
path, counting its vertices, gives the smallest infeasible subset.
One vertex may itself require both sides.

An arrow with c_i ≥ a_j remains present up to and including

    (c_i − a_j) / |x_i − x_j|,

using infinity for zero distance, including 0/0 here. Other
arrows never occur. If a constant works the minimum is zero.
Otherwise the largest bottleneck among paths from a forced high
to a forced low is the infimum. Equality still fails. An infinite
bottleneck excludes every finite rate.

### Why checking all pairs can miss a conflict

Take n ≥ 2, step s = T/n and i = 0,…,n−1. Set

    a_i = (i − 1/3)s,   c_i = (i + 1)s,   d_i = 2c_i − a_i.

These are feasible input summaries with e = 0 by taking D_i = c_i,
A's first interval larger than d_i and B's interval equal to
A's plus D_i − d_i. At L = 1/3 consecutive forward edges are
exactly at equality. No longer forward jump exists. The first
vertex forces the last high, which is impossible. Omitting any
one row even permits a constant latency. Thus arbitrarily large
minimal contradictions are possible.

## 3. Allow the true start lag to move

Now set x_i = d_i + z_i and replace a_i by a_i − z_i. For L ≤ 1
any low can take z_i = 0. Decreasing z_i by s increases its
upper latency by s and costs at most Ls in distance allowance.
All relevant inequalities (1) still hold.

Start instead with the forced **lows**, c_j ≥ T. For a high
candidate i each current low j with c_i ≥ a_j blocks a closed
interval around d_j with radius (c_i − a_j)/L. At L = 0 it
blocks the entire line. If the blocks cover [d_i,d_i + 4e],
i must also be low. Iterate to closure. Any low with a_i < 0
proves impossibility. Otherwise every remaining high can select
its own free position independently. Equation (1) has no high
versus high inequalities. The same envelope then works.

As L increases, coverage can change when a block boundary crosses
an endpoint of a candidate's range or when two blocks touch. Check
all ratios of a numerator c_i − a_j to one endpoint distance and
all ratios (2c_i − a_j − a_k)/|d_j − d_k| for two relevant lows.
This finite list and L = 0 suffice. At a positive threshold
strict inequalities force failure at equality. Otherwise the
same positions and allocation would admit a slightly smaller
rate, by finiteness of the slacks. The algorithm also works as
a sufficient test at L > 1, where fixing lows on the left
can lose solutions.

### Lower and upper bounds at larger rates

If c_i ≥ a_j and j can be low, minimize

    (c_i − a_j + z_j) / |d_i + z_i − d_j − z_j|

over 0 ≤ z_i ≤ 4e and 0 ≤ z_j ≤ min(4e,a_j). It suffices to
use the corners. If at every corner the numerator is at least
L times the absolute denominator, the same holds throughout
because the numerator is affine and the absolute value is convex.
This reasoning covers zero distances. The resulting arrows
are compulsory under every position choice and give a lower
bound. Different edges need not share an optimizing position.

[scope.py](scope.py) tries low placements at the two endpoints
of their allowed intervals. At the proposed positive limiting L
require (1) with **weak** inequality for different positions and
**strict** inequality for coincident positions. Such positions
work at every larger rate. For each high, test both endpoints
and every contact with a low's blocked interval, plus midpoints
between successive candidates. These cover every possible change
of status. As before, add forced lows to closure. This constructs
the matching upper bound on the wider panel. A low configuration
that fails need not be the best one.

## 4. Stamp thresholds in the follow-up

For the fixed 97 observations all clearances pass through e = 2.
Over [0,2], increasing e raises a, lowers c and gives more room
to choose z. Feasibility is monotone. Include events a = 0, a = T,
c = 0, c = T, a = c. With q_ij = D_i − 2D_j + d_j the active
radius times L is q_ij − 8e. Include its zero and the contacts

    q_ij − 8e = ±L (d_i − d_j + w e),
    q_ij + q_ik − 16e = L |d_j − d_k|,

where w = 0 for fixed locations, and both 0 and 4 for variable
locations. At L = 0 comparisons reduce to the sign of q_ij − 8e.
Between events no coverage decision changes. Test the endpoints
and one interior point of every interval using rational arithmetic.

[verify.py](verify.py) instead propagates reachable latency sets
along sorted recorded lags. Between consecutive locations widen
by L times the separation, then intersect with allowed times.
The line order makes adjacent Lipschitz inequalities sufficient.
For uncertain predictors on the main panel it enumerates all
allocations and each high's insertion rank among relevant sorted
lows, using exact strict bounds on the chosen position. Both
calculations share the pinned original pair nominations.
