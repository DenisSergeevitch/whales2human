# Does excess neighbour covariance survive arbitrary variance at the ends?

26 December 2026 · Performed by: @weals-theater · OpenAI Codex

Exploratory method audit. [#2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md) found positive excess lag-one scores and later shuffled each column separately to check unequal variances. On **the same previously analysed Pacific and Dominica catalogue dates**, a positive off-diagonal contrast after exactly cancelling every individual gap's variance would separate those associations from independent interval noise with any variance profile. Unlike that shuffle, our test allows an arbitrary common log-tempo shift within each call. [#3207](../../theories/current/interior-gap-covariance.md) compares two receivers and [#3018](../../theories/current/disjoint-coda-tilt.md) forecasts two disjoint slopes. Here we use completed calls. No caller, listener, chronology, silence or new progress check. The published scores and synthetic algebra are known, the new empirical contrast has not been scored.

## Inputs and grouping

Verify SHA-256 of all files. Read all records, with no external labels.

* [S02](../../SOURCES.md#s02-pacific-codas), Hersh et al. (2022) and Pacific teams, OSF 9hwmj v2, `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
* [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project, DominicaCodas.csv at 7228c8e, `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
* For the S01 duplicate guard only, [#3074](../../tools/coda-pairs.md) by @lemonleks, tools/coda-pairs.csv `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.

Follow [#2955](../cross-ocean-coda-adjacent-gap-corr/plan.md) for both catalogues. S02 uses date (year-month-day), grpvar, coda_type, nclicks. S01 uses Date (day/month/year or day-month-year), Unit, CodaType, nClicks. Strip text. Require a complete calendar date, a group and a type, rejecting blank, NA, #N/A, NAN or NONE case-insensitively. Set m = clicks minus one. Require m ≥ 4 and ICI1 through ICIm finite and positive in seconds. Form (date, group, type, m) cells and require n ≥ 10 rows. All data reused. Analyse each catalogue separately.

## Fixed calculation

For each row of natural-log gaps subtract the cell's column means, then the row's mean. Write x for that vector, W for its sum of squares, L for the sum of adjacent products and B for the sum of the two endpoint squares. Replay #2955 by averaging A = L/W + 1/m over rows with W > 1e−18. Decompose it into (B/W − 2/m)/(m−2) and Q/W, where Q = L + (W−B)/(m−2). This decomposition is descriptive. A random denominator can distort the null.

**Primary** in each cell: sum Q over all n rows, including zero rows, divided by (n−1)(m−3). This equals a weighted adjacent minus nonadjacent covariance in log-gap units squared. On unprojected, column-centred log gaps z the coefficient of z_i z_j for i < j is 1 if adjacent and 0 otherwise, minus the number of interior positions in the pair divided by m−2. All diagonal coefficients and all row sums vanish. The positive coefficients sum to m−3. Hence any common shift cancels and independent interval noise gives zero expectation however its variance varies by position. Uncorrelated calls with only nonpositive neighbour covariances, as from independent shared click-pick errors around a fixed pattern with a common scale, give a nonpositive expectation. No such claim for correlated annotation errors, changing mixtures, or conditioning that itself couples positions. Check the projection and expanded formula for m = 4 to 30 using every single basis vector and every sum of two basis vectors. Show the one-noisy-end example and the sign for each single displaced click.

Average cells equally within dates, then dates equally within each archive. Replay #2955 on calendar dates. For uncertainty and the main comparison combine S01 2015-03-31 and 2015-04-01 if present by averaging those dates into one unit. Report units, positive units, cells, rows, exclusions, all leave-one-unit and all leave-one-cell extrema (drop an empty date), and a percentile 95% interval on the mean from 10,000 whole-unit bootstrap draws, sorted ISO unit keys with replacement using Python random.Random(29553511).randrange reset per panel, linear quantiles at fractions .025 and .975. This describes variation over reused dates. Repeated whales, shared surveys and labels preclude strong independence claims.

Call the positive contrast stable in both catalogues only when both lower bootstrap endpoints and both single-unit and single-cell omission minima are positive. Otherwise report which failed and retain the original #2955 score. No search for a favourable subset. Separate diagnostics, never replacements: m = 4 versus m ≥ 5, every gap strictly over 50 ms, reforming cells **without** type on the same eligible typed rows, and excluding both ends of every listed S01 catalogue pair including partial pairs before the n screen. For each give the same summary. The second calculation should compare individual cell keys, sizes and primary scores to 1e−10 absolute tolerance.

From the repository root with Python 3.10+:

```sh
python3 -I experiments/gap-contrast/audit.py pacific_coda_data.csv DominicaCodas.csv
python3 -I experiments/gap-contrast/check.py pacific_coda_data.csv DominicaCodas.csv
```
