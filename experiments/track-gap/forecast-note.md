# What happens to the published prediction score?

Post hoc after the main and subset scores · 27 December 2026

The [project summary](../../README.md) reports about 13% less squared
error in this comparison. A change in the likeness statistic alone
cannot tell us how this particular number changes. Before calculating
these new scores, keep the original [depth-ahead forecast](../depth-ahead/ahead.py)
with [own-recorder fits](../own-recorder/own_depth.py). This is
a retrospective prediction score. The fit for depth and its scaling
use the full deployment. The test needs the position of the **later**
track to select earlier tracks. It cannot be used live at its first click.

1. Use both [pinned tables](inputs.sha256) separately. Use ble384
and ble705 for development, the ten test deployments in [the original
plan](plan.md) for evaluation. Standardize depth by deployment as in
the main check, with all eligible rows and no hour or neighbour adjustment.
Start with the original 60 to <2,700 s and 2.5g+300 m screen on both
splits. For each later track with at least one partner, x is the simple
mean of the earlier standardized depths and y the later standardized
depth. Fit b = sum(xy)/sum(x²) on development. Report the fractional
reduction sum(y²−(y−bx)²)/sum(y²) on test, one vote per later track.
Positive means improvement relative to predicting zero.
2. Freeze b. Compare (a) the original roster, (b) original predictions
on the later tracks that retain any partner under the primary duration
rule and (c) on these exact same targets use only partners passing
that rule. Give the **paired change c minus b-case** on common targets
and the score on targets losing every partner, with counts. Also
predict zero where all partners are lost and report that score over
the original test roster. As a sensitivity, refit b on the development
pairs passing the primary duration rule, then apply it to (c).
3. With b fixed from step 1, repeat step 2 (except the refit) separately
for original pairs in different files, gaps under 720 s, gaps ≥720 s
and targets outside the two heavy dates. Apply filters before taking
partner means. Do not refit the nuisance regressions. Resample sorted
contributing deployment-dates in each displayed comparison, preserving
both predictions in the paired difference, one entry per drawn date
for each of the original dates in the comparison, 4,000 draws from
NumPy default_rng(1).integers(0,n,(4000,n)), linear 2.5 and 97.5
percentiles of defined draws. Count any failures.

All results descriptive on reused observations. Preserve both signs
and distinguish changes of targets from changes of predictors.
