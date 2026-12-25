# After development, before the separate April replay

An initial parse stopped on a blank focal field outside the panel.
Require explicit 1 and nonzero ID for external pulse references.
No movement score preceded that fix.

History 6.194661°, updated 6.400805°, 35 updates, 16 improvements,
17 losses and 29 ties among 62. Retire under the initial rule.
Other-deployment pulse references were missing on at least one side
of every pair. The upper gain bound under arbitrary role reversals
was positive. Keep the rule fixed on the spent April date.

For diagnostics on both samples, require ≥5 clicks on both views
and first four gaps within 1 ms, with the first three pulse medians
present on both and within .10 ms. This checks correspondence, not
identity. Count the minimum single-event role reversals required
to erase the loss by sorting their equal-date gain increments.
Also reverse labels as a whole by deployment pair. Recalculate the
main predictions with a second implementation using the published
row locators, integer sample indices and scalar historical matching.

The April stress test increased error from 2.8474° to 4.8084°.
Even the best event-wise role assignment lost 1.7290°. The scalar
recount agreed on both panels. As a post hoc size check, compute
the one-sided slope of saving at zero for shrinking by any positive
fraction. Also bound this slope by choosing the better slope per
event across both assignments. If the upper bound is nonpositive,
concavity for each fixed assignment rules out any common positive
fraction under the same history forecasts. Otherwise report the
limit without optimizing a new rule.
