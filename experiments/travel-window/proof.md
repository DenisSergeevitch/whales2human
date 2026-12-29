# Why a sound-travel allowance can be ambiguous

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Calculation and replay](README.md) · [Plan](plan.md)

## Reference time and emission time

Fix the two representative sources A and B and the four buoy
positions from the prediction time. Let an A pulse arrive at the
reference point P at time T, and a B pulse there at T+4. With
direct paths at constant speed c their times of emission would be

    T − |A − P|/c     and     T + 4 − |B − P|/c.

The first pulse could reach B by the second emission only if

    L = (|A − B| + |B − P| − |A − P|) / c ≤ 4.

This is the quantity used in [T-1469](../../theories/current/s09-3of4-pace.md).
The inequality gives zero processing time. It concerns a fixed
point and a hypothetical click at the boundary. Earlier cues can
leave more time. The pace study did not require a click exactly at
either endpoint.

For invented points on a ray from P with A nearer than B, this
reduces to 2(|B−P|−|A−P|)/c. Signs on opposite sides of the limit
can therefore occur even at almost identical bearings. Agreement
in bearing does not generally determine range.

## Finding feasible positions

Write a candidate X relative to P as (x,y,z), let R = |X| and
g_i be the baseline from P to receiver i. A direct path gives
δ_i = |X−g_i|−R. The signed difference refers to the same emission
at both receivers. Subtract squared ranges,

    g_ix x + g_iy y = (|g_i|² − δ_i²)/2 − g_iz z − R δ_i.

This is ordinary time-difference geometry, see e.g.
[Compagnoni et al.](https://doi.org/10.1088/0266-5611/30/3/035004).
We use the same equations in two ways. A constructive search
chooses depth and two slightly changed differences. If the two
horizontal baseline rows are independent, their equations give
x = a + bR and y = f + hR. Solve

    (b²+h²−1)R² + 2(ab+fh)R + a²+f²+z² = 0.

A real root need not give a feasible fit. [points.py](points.py)
checks each rounded proposal against the original three differences
and box, ignoring the perturbed values after proposal generation.

For the proof use the positions as exact published decimals.
With m_i the observed median delay times c, require

    sum_i (|X−g_i| − |X| − m_i)² ≤ (0.0025 c)².

For each distance floor its square root to 10⁻¹⁸ m, using integer
square roots and the exact square. The actual residual in each
component lies within 10⁻¹⁸ m of the residual formed from the
floored distances because their rounding errors have the same
sign. Square the largest possible absolute value then sum. This
certifies a feasible point even on a near-singular layout, subject
to the stated model. Similarly, using the three floored distances
in cL underestimates its upper edge by at most two such units
and overestimates its lower edge by at most one unit.

When the same A and two different admissible B positions satisfy
opposite strict sides of the travel comparison, the tolerance set
does not determine the answer. [verify.py](verify.py) separately
checks the selected points at 85 decimal digits. The integer
bounds provide the proof. A failed search can miss points because
the depth grid and offset grid are finite and A stays fixed.

## A sufficient guarantee over all positions

For this direction of the proof we must include *every* feasible
source. [outer.py](outer.py) first enlarges the residual ball
to the box |δ_i−m_i| ≤ 0.0025 c and intersects the three intervals
with |δ_i| ≤ |g_i| rounded outward. It covers the whole distance
from P to the farthest possible corner by 50 m bins.

For each bin the right side of the displayed horizontal equation
is enclosed by interval arithmetic. The range of δ_i² includes
zero when the interval spans zero. Products Rδ_i use both ends
of each interval. Repeated occurrences of the same quantity
may independently attain their extremes in these bounds. This
can only enlarge the set. Inverting each independent 2 by 2
system encloses x and y separately. Intersect all these bands
with the box and discard an empty intersection. Also discard
a cell if its squared norm interval does not meet the squared
range bin. A singular system imposes no extra restriction.

For a pair of surviving position boxes, let U be their farthest
possible distance by the coordinate intervals. Denote by b the
upper end of B's range bin and a the lower end of A's. Then

    cL ≤ min(2b, U + b − a).

The first inequality uses |A−B| ≤ |A−P|+|B−P|. The second uses
the box constraints directly. A window passes the sufficient test
if every retained pair has at least one bound ≤ 4c. Feasible
examples of both positions prevent a vacuous guarantee.
Insufficiently sharp upper bounds leave the window open.

After scoring, [recheck.py](recheck.py) independently revisited
the primary positive guarantees with rational arithmetic and
25 m bins. It eliminates z in each combined equation before
taking interval limits. At fixed range r the term −δ²−2rδ
is largest at the permitted δ nearest −r and smallest at one
of the extremes. At fixed δ it is affine in r. Evaluating these
three choices at both range endpoints gives a valid enclosure.
This is a numerical cross-check on the same measurement model.
It does not add windows to the original sufficient test.

## Sharing sources inside one time slice

The original panel has at most one row per B in a group at T.
We choose a single A per track by its certified residual alone.
Two ambiguous rows therefore coexist whenever neither row's B
is the other's A. For any collection satisfying this pairwise
rule assign all fixed A positions, then choose the early B
examples on all those rows at once or the late ones on all of
them at once. There is no conflicting assignment. Rows outside
the collection make no simultaneous timing claim.

Make a graph with one vertex per ambiguous window at that time
and an edge per conflict. A largest independent set either omits
a chosen vertex or contains it and omits its neighbours. Recursing
on the two alternatives and taking the larger size is exact for
this rule. The rule can discard other feasible combinations. It
provides no shared history through subsequent time slices.

## Can every contributing click fit the same stationary point?

The [follow-up](history-plan.md) uses each earlier click and the
receiver position sampled separately at each mark. For emission
time t_j and receiver time T_ji, a point X at distance r_ji from
the sampled receiver fits within time tolerance τ only when

    c T_ji − r_ji − c τ ≤ c t_j ≤ c T_ji − r_ji + c τ.

[history.py](history.py) uses the **upper** distance for the right
endpoint and the **lower** distance for the left. This shrinks
the interval, so any constructed point inside is permitted.
At each click intersect over all four receivers. Let m_j be
the largest lower endpoint up to and including click j and
let u_j be the current upper endpoint. Number clicks from one
to n. With s = min_j (u_j − m_j) > 0, choose

    c t_j = m_j + j s/(n+1).

This sequence is strictly increasing because m_j is nondecreasing.
Every added term lies strictly between zero and the slack of
that click. Thus all observations fit in reference order.
The code checks the resulting times both by integer squares
and by a separate calculation with decimal square roots.

This is a constructive test of fixed points explaining a short
history. Receiver coordinates and clocks are taken as given.
The same source may move in reality. A miss does not exclude
that possibility, another fixed point or an alternative match.
The timing at the two hypothetical endpoints still follows
the earlier summary design, with P held at its position at T.
