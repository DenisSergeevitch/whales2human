# Why would two versions with the same direction score differently?

25 December 2026 · T-2914 · Diagnostic added **after** the main result.
[First plan](https://github.com/weals-theater/whales2human/blob/840d89883f6358738824abf3f5c422049c834900/experiments/second-click-forecast/plan.md)
and decision unchanged. The [first scores](scores.txt) show a joint
loss increase of 0.04066 bits per issue. Simply setting the contribution
of S19A line 3462 to zero with the original weights and fits would leave
only about 0.00065. T-2712 already documented the conflicting pace here.
We inspected both rows. The first gap exceeds the second **in both**.

## Separate the order term from refitting the shared inputs

Within the expanded model set the standardized order input to zero
(its training mean in each stage). Keep every fitted coefficient fixed.
Split baseline-to-expanded log gain exactly in this order:

1. baseline to expanded at the mean direction, measuring change from
   refitting the other coefficients, including the intercept
2. expanded at the mean to expanded at the observed direction.

Show all stages for the largest case and group-weighted means overall.
Measure the maximum possible change in that row's realized log probability
by actually reversing z at all three stages with the expanded model fixed.
Also report the sum over reached stages of 2 times absolute order slope
divided by its training SD and ln(2), an upper bound by the derivative
of binary log loss. Try the reversed input on every row as a diagnostic.
No causal decomposition. Attribution depends on the chosen reference.

## Change only common inputs

Use S01 as in [T-2712](../shared-tempo-audit/field-result.md), original
Sharma et al. CSV, SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
Require a unique matching REC and decimal start and the complete vector
after removing sub-ms gaps on line 3462. Vary the four A features
(log mean, absolute contour, count, span) over all 16 subsets replaced by
their S01 equivalents for this issue only. Compute the mean marginal
change in joint gain from each replacement over the 24 feature orders.
Intermediate combinations are algebraic probes, possibly impossible in
sound. Keep z and the acquired histories and all targets fixed.

Finally, refit after bounding every held-out continuous baseline column
to its training range per stage (no change to training), and separately
rerun selection after collapsing positive gaps under 1 ms in **all**
complete S19A rows. Rebuild times, counts, history, conflicts, locks and
scores. Also rerun replacing only the matched 3462 series. Check for
changed issues and targets. This artificial stress test is no substitute
for checking audio. Report all results. None can promote the forecast.
