# Does one field day update a Pacific opening-tempo forecast?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Preceding years may capture a stable local repertoire. A new
season might instead bring a different mix of calls or callers.
Predict the **next days' median opening tempo**, before hearing
any of their marked codas. Test whether adding the first recorded
day at the same site in that year improves the historical forecast.
The unit is an archive day. There is no known listener, exposure,
caller identity or independent recording effort. Changes in sampling
can resemble a change in behavior.

Use [Hersh et al. S02](https://osf.io/download/9hwmj/?version=2)
version 2, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Keep complete ISO dates matching year, unique (date, grpvar,
coda_number) and location loc. Use only the first two gaps of
calls with at least three marked clicks and both gaps ≥15 ms.
For each retained call measure ln(2 / (ICI1 + ICI2)) with gaps in
seconds. The daily target is its median within site and date.
No ending, duration, spectral or clan assignment enters. Known
S02 date exclusions, sites, year and day coverage, a few example
rows, and earlier archive studies were inspected before this plan.
No annual forecast has been scored.
[#204](https://github.com/DenisSergeevitch/whales2human/pull/204)
used regional shapes to study changes of voice. [#623](https://github.com/DenisSergeevitch/whales2human/pull/623)
tested continuation after click four against different template pools.
Here the forecast concerns a new day at a revisited site.

## Calendar rule

For each (loc, year), use the first calendar date in that archive
cell as the update. Never replace an unusable first day. Require
at least five usable calls that day. For history take the median
daily target across **all** strictly earlier years at the same
site, using only days with ≥5 usable calls. Require at least two
such historical days. After the first day lock these forecasts
for every strictly later date in the same site and year.

* Historical value H.
* Update (H + first-day value) / 2.
* First-day value alone.
* Placebo (H + latest qualifying historical day's value) / 2.

Score later site-days with ≥5 usable calls and count those omitted.
Primary loss is absolute error in log tempo. Average over test days
per site and year, then sites within test year, then years equally.
Gain is historical loss minus updated loss. Compare also the update
against the placebo and first day alone. Report errors per cell,
per-year gains, fixed-forecast year deletions, equally pooled day
gain and the largest improvement and failure. Report years and
sites with no eligible forecast. A year may train later predictions.
To avoid presenting these as independent experiments, give the
leave-one-year range and a one-sided sign reference on primary
year gains as a descriptive check. Enumerate all year sign flips,
count ties within 1e−12 against the update, assume independent
symmetric gains only for this reference.

## Falsification

1. Remove the location with most scored days (tie by loc), keeping
   other predictions fixed. Recompute with equal year weighting.
2. Retain targets at least seven calendar days after the update
   to challenge reuse of one short encounter.
3. Recompute daily medians after keeping one copy of each exact
   (ICI1, ICI2) pair per site-day. Keep the original ≥5 count rule
   on the remaining unique pairs. Rebuild all forecasts.

Require at least 20 scored days, five years and three locations.
Less is inconclusive. Retire the update if its primary error rises.
Call a gain promising only at ≥10% relative reduction, a positive
gain after every year deletion and all three challenges, better than
the placebo and first day alone, and a sign reference ≤.05.
Otherwise inconclusive. Preserve every result, independently check
the paired scores, and withhold claims about specific whale behavior
until recordings link dates to animals and survey methods.
