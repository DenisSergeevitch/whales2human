# Why the two solvers disagree

Post hoc diagnostic plan, 21 December 2026. Preserve
[the original protocol](retained-pauses-plan.md). On 174 complete
windows there are 166 returns and eight with no further B start
inside 30 s. Using the frozen #925 fitter, Start minus Prefix was
+.001454 and −.049792 on the two dates, mean −.024169. Its null
95th percentile was +.028102 with 109/199 shifts as high. An independent
Newton calculation gave +.033001 and −.049742, mean −.008371.
Both fail. The discrepancy matters for the selection comparison.
For returns alone the first date gives −.007811 vs +.024997.

## Observed problem

The two largest discrepancies are sw140b file 25, rows 13 and 62,
both followed by a B start within half a second. In development the
earliest gap was .8478 s. The first of six unpenalized hazard levels
has **zero events in 1,982 bins**. With finite other coefficients,
decreasing its intercept strictly increases the objective. The first
intercepts from #866's default fitter are −17.266 (Start) and −16.155
(Prefix). No finite optimum exists for that intercept. The value at
a numerical stopping rule is not a calibrated forecast for these
unexpected hits.

## Fixed checks before computing the sensitivity

1. Keep the original outputs. For each model report risk counts, hits
   and first intercept. Split Start minus Prefix into first-band hits,
   first-band waits and later contributions using the original fit.
   In all four panels also score after tying the two forecasts in
   the first band, on the original anchor denominator. This preserves
   every later prediction. Do not delete the early cases.
2. Refit all five models on the same training bins, adding half of
   one synthetic hit and half of one synthetic wait **only at the first
   baseline level**, with all standardized covariates set to zero.
   Keep training scales and the slope penalty unchanged. Solve to
   maximum absolute gradient below 1e−6. This is a numerical sensitivity,
   no claim that the implied rate is biologically correct. Require
   the two implementations to agree within .0001 bits per anchor on
   each date. Recompute the main and diagnostic panels and use the
   identical shifted stream draws. No change to the original verdict.
3. Audit #925's two date groups for any events in this band. Separate
   an extrapolation problem on transfer from small solver-dependent
   waiting probabilities. Report the May arrival gaps, counts and
   role credits for the two out-of-support hits. Check their timing
   against the prior and next series on this sheet. No manual relabeling.

Prediction for the check only. Removing the unsupported contrast
should move the 20 May difference toward the Newton value. Measure
whether keeping nonreturns changes the winner with the stabilized
fit and with tied early predictions. Show both directions if they
differ. These comparisons are exploratory on the same examples.
