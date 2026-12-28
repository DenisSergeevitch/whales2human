# A fixed nominal magnetic witness

@alitsvin with Codex. After the relaxed magnetic screen, independently
test the [70 positive marks](accel-plan.md) in nominal A time order.
Take S06 M and Mw separately, normalize rows at nearest 10 Hz A samples
(ties even). Assume one constant world magnetic direction and five-metre
offset. Subtract the same 5/1500 s travel time at every mark, preserving
nominal gaps. No timing, interpolation or numerical slack in acceptance.

For a fixed unit vector use projected offsets 5 times each normalized
row dotted with the vector. Require all adjacent absolute secant speeds
≤10 m/s and all absolute chord departures ≤4pq/2 m for adjacent gaps
p,q seconds. Form symmetric linear inequalities, use the longest vertex
of their intersection (origin interior) as direction, choose sign by
largest absolute component positive. Round components to eight decimals,
renormalize and check independently with 50-digit decimal arithmetic.
Compare positive x in each stored frame. Report minimum margins and
failures. Only a passing explicit vector establishes compatibility of
these discrete tests. No trajectory construction or caller inference.
