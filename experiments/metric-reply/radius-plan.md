# Certifying the needed radius

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

A detail of the [planned range check](plan.md), fixed before
running the metric test. Work in distance units, expressing
time as common speed times time. Use 0.0001 mm integer units.

For compatible choices of arrival positions in their time boxes,
write A_i and B_j for selected arrival times, u and v for emission
times, d for measured receiver distance. Optimize all pairwise
distances and emissions by a full linear program. Use a proposed
solution to suggest A and B, then certify them after rounding
and closure under the row and forward timing inequalities. The
full program can also give lower bounds. Round dual weights to
nonnegative integers divided by 10⁹. Bound any stationarity
residual by a box containing every candidate better than the
explicit witness. Use outward integer bounds on receiver distances
in all signs. Give aggregate extrema in metres rounded outwards.

A candidate direct construction for R = 0 sets the distance of
the sources to v − u. In addition to each row's own upper bound
on its emission time from the two-edge triangles, require

    2v ≤ A_i + B_j − d(P_i,Q_j),
    2(v − u) ≥ B_j − A_i − d(P_i,Q_j).

Take the latest allowed v and then the latest allowed u. Check
all inequalities explicitly. Try the same construction at
positive R in synthetic cases, replacing source distance by
v − u − R. For the no-reply-constraint comparison the two source
stars can be joined through the receivers without a direct edge.
Any disagreement with the full program stops the dependent claim.
Preserve a gap between lower and upper bounds.
