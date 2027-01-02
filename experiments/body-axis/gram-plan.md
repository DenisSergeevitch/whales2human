# A matrix certificate without covering a sphere

@alitsvin with Codex. Independently check the [rigid plan](rigid-plan.md)
on the same 70 marks and 68 consecutive triples. Compose Rz(head)
Ry(−pitch) Rx(roll) from nearest nominal A samples, check orthogonality
and require row three to match normalized Aw within 1e−5 per entry.
Use the same M, timing slack and half-product. At each cap 4 and 12
form Q = MᵀM − (slack + cap × half)² I. Any surviving unit direction
has nonpositive quadratic form for every Q.

Maximize the smallest eigenvalue of a convex combination by a linear
program starting with the three coordinate directions. Add the lowest
eigenvector as a constraint until the gap is below 1e−9 m² or 200
rounds. Clip weights to nonnegative and normalize. Check a positive
lower bound by exact leading minor signs for the resulting binary64
matrix shifted by the computed minimum eigenvalue minus 1e−8 m².
Report full and leave-one-series results without bridging. A positive
verified bound suffices even without convergence. Otherwise this test
is inconclusive. Numerical slack does not cover sensor error. No
anatomical inference or new dates.
