# Why can the true mirror lose?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Exploratory follow-up to the [first plan](plan.md) after seeing the
published and reproduced controls, initial side-panel losses during
the main run, the angular checks and common-record counts. No fit
cost at a known feasible point or extra start has been evaluated.

Only the two synthetic mirror panels are eligible. Use all 244
velocities per panel at the true 280 m spacing and exactly the
original data, loss, optimizer, four starts and quality rules. The
data generator supplies feasible parameters in **both** fitted
families. The early residual sum of squares plus the regularization
at those parameters equals the penalty alone up to rounding. Any
returned objective above this feasible cost by more than 1e−8
in absolute units proves a failure to minimize. Smaller cost alone
cannot certify optimality or good extrapolation.

Recompute both selected fits and their objective values. Confirm the
baseline late losses against the main run within 1e−6. Add the true
parameters as a fifth initial point to both procedures, retaining
the four-start result on an exact tie. For the image supply the true
first velocity, for two trajectories also supply its reflection.
Use the true initial positions, baseline bearing zero, yaw zero and
common clock bias 100 ms. Run the same 100-evaluation least-squares
procedure. Select by penalized training cost even when capped. No
late observations participate. This is an oracle stress test. It
cannot be used when the geometry is unknown.

Report the number of fits worse than the known feasible point by
model, counts among original false wins beyond .119075, fifth-start
selections, lost and gained false wins and physically admissible,
uncapped false wins. Report whether any false wins remain after
the extra start and whether fixing the true parameters without
refitting really gives the same held-out observations for both
models within 1e−8 loss units. Do not assign a cause to unresolved
cases or revise the main threshold.
