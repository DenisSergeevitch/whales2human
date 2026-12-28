# Independent clockflex search check

@alitsvin with Codex. Validate [clockflex](id-clockflex-plan.md) on the
single pair minimizing total original list lengths, ties by lowest
combination index. Earlier loss experiments on these dates are known.
Choose before scoring, without inspecting the implementation.

Use id_clockloss.load and pairs, first sorted tag of each of the
eight T-1627 dates, all combinations in order. Plant the chosen pair
with seed 363900+i, minimum three interior background marks per
window. Preserve Y in all cases. Score blank, first two copies only,
all four copies and joint (add 0.0005 times source elapsed seconds
within each copy, omit fourth click from first two copies). Keep
original jitter. Stop at coverage if no plant.

Independently enumerate target endpoints for both directions. Require
source eight consecutive marks with gaps [0.1,2] s and population
SD >0.025 s. For each endpoint pair intersect the admissible slope
intervals for each retained mark, allowing exactly one skipped interior
source ordinal. A matched elapsed pair u,v admits b in [-0.001,0.001]
with |v-u-bu| ≤0.002 s. Arbitrary extra target marks, strictly ordered
matching, no target shape filter. Union both directions by X,Y start
indices. Independently count the maximum separated X minute support
(greedy earliest then ≥2 minute numbers later) in closed two-second
X minus Y lag bands starting at observed lags, ties earliest lower edge.
Report origin counts, winning minutes and decisions. At least three
minutes triggers either negative. Positives also need lower edge within
two seconds of plant. Any disagreement with primary on these quantities
fails reproduction. No performance inference from a selected pair.
