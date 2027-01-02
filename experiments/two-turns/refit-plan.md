# Can fresh positions fit all four channels at a quarter sample?

29 December 2026 · T-4961 · Performed by: @weals-theater (with OpenAI Codex)

This exploratory extension follows [the frozen examples](raised-plan.md).
All 14 passed at half a sample and all missed a quarter on the raised
pairs. I know all measurements, including peak heights. None of the
following can count as a new acoustic test. In particular a successful
refit cannot change the misses.

Keep every constraint of the [two-pair model](plan.md), including X
as A1 to B3, Y as B1 to A3, sound speed 1500 m/s, 281 m baseline,
40–828 m heights, 100–2500 m ranges throughout, 50 ms minimum gaps,
±2 ms for each of the 16 marks, one shared clock, both yaw adjustments
within 10° shared across cases and across alternatives. Use the same
nominal sensor heights, no delay bias, three winning lags per pair and
both plane and spherical predictions as in [the raised check](raised.md).
Keep the neighboring timing envelope. Change only the lag tolerance
to **0.25 sample on all six pairs** and allow a fresh search over
the previously free variables. Test ++, +− and −+ together at 2 m/s.
Repeat at 4 m/s and with −− at 6 m/s. Also try to extend the equality
construction of [the timing bound](threshold-plan.md) to all four
channels at **half** a sample, without claiming the quarter-sample
threshold carries over from the base.

Success for the primary question requires at least one repeating and
one changing lead at 2 m/s with a common calibration. Publish all
coordinates checked by direct substitution for any claimed possibilities,
including separate checks of plane, spherical and mark errors. Test the
same poses with a reversed mounting and with the two remote pulses
exchanged. In addition, seek an analytic lower bound on the worst lag
error from the unit-length constraint on local plane directions. Show
whether the allowance could be reduced to 1/8 sample. A failure to fit
alone excludes nothing. Do not select among rival correlation maxima
or drop curves. No new date, path assignment or biological claim.
