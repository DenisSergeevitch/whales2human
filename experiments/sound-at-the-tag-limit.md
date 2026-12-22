# How much could one linear correction save?

Post hoc check for [the plan](sound-at-the-tag-plan.md), 21 December
2026. Keep the original result. Energy saved .01069 m over Schedule
on four positive deployments out of seven, short of .25 m and six.
Persistence averaged 18.38063 m against 19.57601 m for Energy.
One observer swap helped. We know the outcomes.

Could the linear correction simply have been shrunk too much?
Keep Schedule predictions fixed. Compare the best possible test MAE
over **all real multiples** of each of two fixed directions separately.

1. Energy prediction minus Schedule prediction. Multiplier 1
   recovers the fitted prediction. This includes changes in penalty
   geometry when adding a correlated feature.
2. SELmax minus its ordinary least squares projection on the full
   Schedule design with intercept. Fit the projection only on 2016
   rows using standardized columns and a minimum-norm solution,
   then apply to 2017. The residual removes the part predictable
   by a linear combination of existing columns on training data.

One coefficient across tags for each direction. Compute the exact
piecewise-linear minimum at a weighted median of (truth − Schedule)
divided by direction, weighting by absolute direction divided by
the deployment's row count. A zero direction contributes fixed loss.
Check with an independent implementation. Report the gains against
.25 m, the minimizing coefficients and the ceiling for each deleted
deployment. If either ceiling reaches .25, the magnitude objection
remains open for that direction. Otherwise changing this one coefficient
cannot reach .25 on these examples. Neither hindsight coefficient
is a deployable forecast. This does not bound nonlinear models,
joint refitting, or different clocks. No change to the primary decision.
