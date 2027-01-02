# Does one magnetic projection suffice?

@alitsvin with Codex. The [full orientation result](gram.md) is known.
Reuse the same 70 marks at nearest nominal A samples, 68 time-sorted
triples, timing uncertainty and [Gram certificate](gram-plan.md).
Replace each rotation with one row, the stored S06 M vector divided
by its norm. Repeat separately with Mw. Reject zero or nonfinite rows.
Assume a constant world magnetic direction and a fixed unit vector
in the chosen sensor coordinates. Their five-metre projected offset
is five times the normalized row dotted with the unit vector.

Use the original slack with row Euclidean norm replacing spectral
norm. Compute convex lower bounds at 4 and 12 m/s², full and omitting
one series without bridging. A positive bound excludes all directions
for this projection model. Otherwise the certificate is inconclusive.
No gravity or heading input for M, no presumption of independent
sensors, source or calibrated magnetic stability.
