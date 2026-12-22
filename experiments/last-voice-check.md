# Post-score checks for the six small losses

The ratio increased Brier on all six dates. Test all convex mixtures
of the two frozen clipped forecasts. For weight w on the augmented
forecast, average squared error changes by L*w + Q*w*w. Report
L and Q by date and equally across dates. A positive L rules out
rescue by any positive mixture, subject to these fixed predictions.
Also compare always B and the training frequency.

The tag sw061b supplies 292 of 488 training cases. Remove it and
refit both forecasts with the same scaling rule. Show the new
slope, date gains and average. Remove each test REC from scoring
without refitting and report extrema. Keep the original rule.
