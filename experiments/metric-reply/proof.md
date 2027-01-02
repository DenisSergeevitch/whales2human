# What the receiver distances alone imply

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study](README.md) · [First plan](plan.md) · [Range correction](radius-correction.md) · [Five-slope follow-up](five-plan.md)

Use distance units throughout. Multiply every time, including
an allowed reaction delay R, by the common sound speed.
P_i and Q_j are receiver positions at the respective arrivals
of the two proposed emissions. The positions can differ between
rows, even on one device. The measured receiver metric is d.
We want to add source points X and Y in **some** metric extension
of d. Coincident points may be identified. No Euclidean embedding
is required for the new points. We give the construction here,
without claiming priority for the underlying metric or graph ideas.

## One row

Write [L_i,U_i] for an arrival interval, u for the emission time
in distance units and x_i for the travel distance. Arrival is
u + x_i. Necessarily

    L_i ≤ U_k + d(P_i,P_k)                         (1)

for every i,k on the same row. This is sufficient. The earliest
admissible arrival function

    A_i = max_k (L_k − d(P_i,P_k))

lies in the boxes and is 1-Lipschitz. Likewise the latest function
uses the minimum of U_k + d(P_i,P_k). For any such arrivals take
u sufficiently early. Then x_i = A_i − u satisfies both
|x_i − x_k| ≤ d(P_i,P_k) and d(P_i,P_k) ≤ x_i + x_k. Joining the
new point to each P_i with an edge x_i preserves all distances in
the shortest-path metric.

## The exact ceiling without a range cap

Write A and B for the two rows, with bounds marked by superscripts
A and B. Use emission times u,v and require v − u ≥ d(X,Y) + R.
For every i,j,

    A_i − u ≤ d(X,Y) + B_j − v + d(P_i,Q_j).

Consequently

    R ≤ C = min_{i,j} (U^B_j − L^A_i + d(P_i,Q_j)).   (2)

If both rows pass (1), the bound is sharp. Choose A earliest and
B latest as above. Then A_i − B_j ≤ d(P_i,Q_j) − C. To see it,
apply (2) to any k,l, subtract d(P_k,P_i) and d(Q_l,Q_j) from
L^A_k − U^B_l and use the receiver triangle inequality.

For any R ≤ C choose t = v − u large enough that D = t − R ≥ 0
and B_j − A_i ≤ 2t − R + d(P_i,Q_j) for every i,j. Move both
emissions sufficiently early together. With x_i = A_i − u and
y_j = B_j − v, the within-row conditions hold and

    |x_i − y_j| ≤ d(P_i,Q_j) + D,
    d(P_i,Q_j) ≤ x_i + y_j + D.                    (3)

Join X to all P_i, Y to all Q_j, and X to Y by an edge D.
On any shortest simple path, every visit to just one source
between two receivers can be replaced by the corresponding
receiver edge. A visit to both via D also cannot shorten a
receiver distance, by (3). A measured source edge cannot be
shortened through its own row or via D and the other row, by
the difference inequalities. Thus shortest paths give the desired
extension. If the added edge itself shortens, the response
inequality is only easier. This proves sharpness, including exact
equality, and also the signed maximum when C is negative. A
negative ceiling rules out every nonnegative reaction delay.

**Why common order is weak in this model.** If the two boxes have
equal half-widths and each recorder sees a gap g_j, (1) gives

    U^B_j − L^A_i + d(P_i,Q_j) ≥ g_j − d(P_j,Q_j).

Thus gaps larger than the distance each recorder moved, expressed
in the same units, already imply C ≥ 0 for consistent rows.
This explains the expected loss of the old common-order exclusions
without a range cap. In contrast, bearings of direct rays can
force the sources far apart.

## A sharper question with finite range

Hereafter R ≥ 0. Require every x_i,y_j ≤ m. We seek the smallest
m. Cross distances to points where a source was not observed
are unrestricted.

### Certifying a proposed answer

[travel.py](travel.py) first adjusts candidate arrival times
inside their boxes by closing the inequalities

    A_i ≤ A_k + d(P_i,P_k),
    B_j ≤ B_l + d(Q_j,Q_l),
    A_i ≤ B_j + d(P_i,Q_j) − R.

Use distances rounded down on the right, so every retained mark
is safe. Close by shortest paths. For constraints z_i ≤ z_j + w_ij
the minimum required z_j is max_i(L_i − w_ij) with closed weights.
Lift any proposed upper values to these minima and clip to U.
Taking min_j of those clipped values plus w_ij then respects the
lower values, upper values and constraints. A failed inward
rounding attempt would leave the certificate open.

For these fixed marks choose the latest v satisfying
2v ≤ B_j + B_l − d(Q_j,Q_l). Choose the latest u satisfying

    2u ≤ A_i + A_k − d(P_i,P_k),
    2u ≤ A_i + B_j − d(P_i,Q_j) − R,
    v − u ≥ R,
    2(v − u) ≥ B_j − A_i − d(P_i,Q_j) + R.

These are precisely the remaining conditions of the graph
construction. The second inequality corrects the
[initial plan](radius-plan.md), which used v instead of u and
could require excessive range. Round outwards against the witness
and check the inequalities again. This gives an upper bound.

[program.py](program.py) independently includes **all** unknown
distances and triangle inequalities with at least one source,
emission times, arrival bounds, caps and the desired response
inequality. For the unbounded check maximize v − u − d(X,Y).
For the radius check minimize m, represented by cᵀz subject to
Fz ≤ g. No hidden variable bounds. Every nonnegative weight
vector w yields

    cᵀz ≥ −wᵀg − B ||c + Fᵀw||₁

when every coordinate has absolute value at most B. For any
candidate no worse than the explicit witness use the largest
absolute arrival bound plus the receiver diameter plus twice the
witness radius. This covers the two emissions, every cross
distance through a measured receiver, the source separation
through two receivers and the cap. Round the numerical dual
weights to nonnegative multiples of 10⁻⁹. Replace g by its
componentwise upper enclosure and compute the expression with
integers, rounding the lower bound down. A numerical optimizer
status alone is never the range certificate.

## Five slopes give the exact minimum radius

This [follow-up](five-plan.md) also makes a direct solver possible.
Assume (1) and R ≤ C. Put t = v − u ≥ R and D = t − R.
On the list of receiver nodes use an auxiliary metric that adds
D to **every cross-row distance** and keeps within-row distances.
This is a metric up to coincidences since it is a sum of two
metrics allowing zero distance. The difference constraints on
the two stars are exactly 1-Lipschitz continuity under this
auxiliary distance.

### The largest permitted star lengths

For fixed u,t,m, form an upper envelope by taking the minimum
over all upper marks minus their respective emission time plus
the auxiliary distance, also capped by m. Every feasible vector
of star lengths is bounded above by that envelope. The envelope
itself satisfies the difference constraints. We need only check
the remaining **lower** requirements on it, namely the lower
arrival marks and the sums of star lengths. Explicitly set

    α_i = min(min_k(U^A_k + d(P_i,P_k)),
              min_l(U^B_l + d(P_i,Q_l) − R)),
    β_j = min_l(U^B_l + d(Q_j,Q_l)),
    γ_j = min_k(U^A_k + d(P_k,Q_j)).

Then the largest lengths are

    x_i = min(m, α_i − u),
    y_j = min(m, β_j − v, γ_j − u + D).

By (1) and (2), α_i ≥ L^A_i and β_j ≥ L^B_j.

Let P = max_i L^A_i. Necessarily u ≥ P − m. Without loss set
u = P − m, **keeping v fixed**. This can only increase D, x_i
and y_j. The first arrivals become min(P,α_i), still above the
required lower marks, and second arrivals cannot decrease.
Thus neither lower mark nor length sum can fail after this change.

### Only the emission gap remains

With u = P − m the remaining lower arrival constraints are

    t ≥ T = max(R, max_j(L^B_j − P), max_j (L^B_j + R − γ_j)/2).

Indeed the second arrivals are min(P + t, β_j, γ_j + 2t − R).
The optimal lengths take the form x_i = m − p_i and y_j = m − q_j
with

    p_i = max(0, P − α_i),
    q_j = max(0, P + t − β_j, P + R − t − γ_j).

For given t the smallest 2m is the maximum of

    d(P_i,P_k) + p_i + p_k,
    d(Q_j,Q_l) + q_j + q_l,
    d(P_i,Q_j) + p_i + q_j + R − t

over all indices. Include identical indices to force each length
nonnegative. Expand the maxima in q. Every term is linear in t
with slope from {−2,−1,0,1,2}. For each slope s retain only the
largest intercept b_s. A height H is feasible exactly when
t ≥ T and b_s + s t ≤ H for all five slopes, so the optimum is

    2m* = max(b_0,
              max_{s>0} (b_s + sT),
              max_{s>0,k<0} (s b_k − k b_s)/(s − k)).

Each term enforces either a horizontal line, an upper bound on t
consistent with T, or a lower bound consistent with an upper bound.
This proves attainability. Without a response constraint optimize
the two rows separately by the same first-row formula, omitting
all cross terms. No linear programming library is required for
[five.minimum](five.py).

### Precision

Inputs use 0.0001 mm per unit, exactly 14,691 units per µs.
[travel.py](travel.py) compares a + √s with b + √t by checking
signs before squaring integers. Integer thresholds in (1) and
(2) are decided exactly by floors. [five.py](five.py) encloses
the continuous optimum from both sides. For an upper bound use
lower distance enclosures inside α,β,γ and upper ones in the
three length sums. This increases the losses p,q and the required
T or leaves them unchanged. Reverse for a lower bound.
This evaluates a monotone expression without assuming that
rounded distances themselves form a metric. The artificial
[checks](checks.py) include exact shortest-path completions,
tangencies and comparisons with a separate full optimization.
