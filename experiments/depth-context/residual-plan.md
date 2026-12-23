# Local diagnostic, 22 December 2026

Before decomposing the errors, the overall Brier results were known.
Do the simpler model's gains survive after removing mean residual differences
within each date? Use frozen day predictions on the #1065 context subset
with history. For both label panels compare rhythm with rhythm_now and
context with now. Split each date's MSE into squared mean residual and
population variance of residuals. Average differences equally over dates.
Look for lower variance in both panels under each date deletion. Show
how many dates improve. This is diagnostic only. Test labels enter the
decomposition, never a recalibrated forecast. No equivalent decomposition
found in the local spectrum and depth reports, upstream snapshot 3428729b0.

This note was local before the residual split and is being committed
after scoring. The subsequent covariance breakdown is post hoc.
