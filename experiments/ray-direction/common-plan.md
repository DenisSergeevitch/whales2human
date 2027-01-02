# Do both explanations fit the very same receiver positions?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Dated extension to [fit-plan.md](fit-plan.md), T-4103. Keep all earlier
totals and eligibility. Of the 58 cases left after [plan.md](plan.md),
33 have new one-source fits. All 33 are stationary after rounding, but
32 examples adjust the stations within 2 m. The 22 overlaps with the
earlier two-location solutions need not have the same station positions.
This question and the next checks were chosen after those results.
The previous release had 14 same-position ambiguities.

For every new one-source fit take precisely its first accepted station
correction per buoy. Apply it to both sampled positions, before any
surface mirror. Keep the clock shifts at zero. Try two independent
direct positions **at the corrected stations**, without changing the
one-source example. Include all 33, even if a two-location fit without
correction was not previously found. Report how many permit both
explanations for identical station positions. Separately report
how many of these have the one-source solution inside the same
search window as both direct positions. No search failure counts
against either explanation.

Use [T-4006's direct search](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/rays.py)
on the two rows separately, exactly as in the synchronized release.
For each row try independent timing perturbations of 0, −450, +450,
−900, +900 µs per station in that order. Invert differences of
squared ranges to write the displacement from the reference as an
affine function of the reference range. Skip a singular system.
Solve the resulting scalar quadratic in ascending root order, using
the linear equation if necessary. Skip negative candidate ranges
at any station. Require depth in [1,2000] m and each horizontal
coordinate within 25 km of that row's four-station corrected mean.
Round positions to mm and times to µs, nearest with ties even.
Use the first pair passing the T-4006 checks in nested row order.

Test each returned pair independently with exact integer comparisons
and a second calculation using decimal square roots. The distance
between the two locations must exceed 10 m/s times the absolute
emission time difference. All eight marks must be within 1 ms.
For the common search-window tally, repeat both depth and horizontal
bounds after rounding, applying the corresponding station mean to
each direct position and both means to the stationary source.
This is a numerical window for comparison only. No local water
depth or range plausibility has been verified. Compare the number
of new same-position ambiguities to zero, and retain the original
14 separately. Keep every position, timing and assignment private.
