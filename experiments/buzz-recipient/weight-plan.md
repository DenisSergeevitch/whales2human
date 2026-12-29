# Was the weight wrong?

27 December 2026 · Post-score challenge to the [fixed test](plan.md).
The fixed F lost .004000 nats per recipient to H, with one pair
beating H, C and G together. No change to that decision. These paired
forecasts may put too little or too much weight on the latest flag.
Follow the [parent's convexity check](../../theories/failed/buzz-side.md#could-the-gain-over-c-be-specific-to-the-other-whale)
on the **absolute** score. Only the nominal event times, identical
data, labels, fits and weights.

Replace ln(1.5) in the update to C by a nonnegative multiplier b on
X_A − q. Minimize equal-pair mean loss, first with a common b, then
even allowing each pair its own b. Differentiate the log loss with
respect to b, averaging (forecast probability − target) × (X_A − q).
If the derivative at zero is nonnegative, zero minimizes the loss.
Otherwise double an upper bracket from one until the derivative is
nonnegative (abort if no bracket through 1024), then bisect 60 times.
Bound the minimum from below by the loss at the lower endpoint minus
the bracket width since the slope has absolute value ≤1. Compare with
H and H minus .002. The best weights have seen all the answers. They
can bound this family, never improve the recorded forecast.

To separate the cost of adding context from the effect of the cue,
also report the parent's fixed D, adding ln(1.5) × (X_A − q) to H
instead of C. Report H minus D by pair, mean and omissions, and repeat
the same shifts and mixture on D. D still uses both animals through q.
Do not tune it. Show the largest increase in absolute log loss from H
to F and the largest from G to F across recipient minutes (first in
pair, time, then L/R order on ties). Use the original R target keys.
