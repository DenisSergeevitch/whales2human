# Could a lower weight save the forecast?

26 December 2026, after the [planned](plan.md) score. Losses rose by
1.7806 m on QR and 1.5278 m on the two caller sides. The early A gains
had opposite signs. Keep every forecast and row. Test one alternative
explanation for the pooled loss, that the adjustment was too large.

Multiply the flagged extra closures by one common weight w in [0,1].
This interpolates the forecasts. On the caller sides this also represents
any equal extra approach from 0 to 30 m. On QR it scales the predicted
distance change, without recomputing the angle formula at a new step size.

For each endpoint separately give the best possible gain after looking
at the answers. Absolute loss is piecewise linear. Check 0, 1 and every
interior weight at which any forecast equals observation. Report smallest
minimizer, best gain, and right derivative of mean error at zero (positive
for a forecast already too high or tied, negative otherwise, weighted by
the extra closure). Equal side weights within row. A nonnegative derivative
on either endpoint prevents joint improvement for any positive weight by
convexity. Otherwise a sufficiently small weight improves both here by
construction, with no validation. Cross-check via sorted breakpoints
or a second implementation. No change to the original verdict.
