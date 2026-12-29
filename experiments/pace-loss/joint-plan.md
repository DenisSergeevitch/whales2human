# Can a change of dependence alone erase the tilt?

T-4277 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Final follow-up after the [main results](plan.md) and
[reweighting check](shift-plan.md). At measured level ≥20 dB,
96 vs 77 retained equivalents on the six targets. Erasing that
difference needs 1/2 of the design mass moved across levels, 5/66
across donors or 19/792 across unrestricted cells. Even for cells
the gap stays positive when each weight can change by at most 50%
of its value. I have yet to optimize under fixed margins.

Suppose we know **both** the donor frequencies and the target
frequencies, and both are identical in the two planted arms.
Can an unknown association between them erase the difference?
Keep the observed paired outcomes fixed. Give every donor its
original 1/66 marginal, every target its original 1/6 and use
the same new joint distribution for both arms. Study rule 2 of
the primary design only. Require positive selected mass.

For each of two distances find a closest attainable equality
or certify the obstruction. The first is total variation from
the product design. The second is the largest absolute deviation
of any one cell's weight from its original weight, divided by its
original weight. These may have different optimizers. Compare
the second with the free-cell threshold and derive the elementary
weighted-median bound for a symmetric relative change when it
does not exceed 100%.

Use a linear program with row, column and retention constraints.
For the first distance use auxiliary variables bounding positive
mass increments. For the second use a single bound on increase
and decrease. Float optimization can suggest certificates but is
insufficient. Verify primal feasibility, dual feasibility and
equality of values with rational arithmetic or report an unresolved
bound. If needed, separately maximize yield at equal optimal
distance. Confirm with a two-by-two example. Report aggregate
distances and selected masses only. No raw pairing, deployment
identifiers or witness table. This is a fixed-design limit.
It leaves the primary decision and field interpretation unchanged.
