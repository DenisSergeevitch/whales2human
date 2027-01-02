# Could one common pace explain the link between both ends of a call?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory moment test

On the same Pacific table as [#3523](../gap-contrast/README.md),
[@kviz781’s #2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md)
and [#2957](../../theories/current/cross-ocean-coda-linear-vs-curved-contour.md),
a positive cross-covariance determinant between two early and two late
gaps would discriminate a timing tilt plus common pace from just **one
linear factor with any position-specific loadings**. Earlier studies
reported positive neighboring covariances or excess tilt. One uneven
loading profile can itself give both. [#1374](../../theories/current/inner-clock.md)
also compared timing models. Those results and earlier timing audits
are known. These data are spent. No reserved test, fitting, forecasting
or progress claim.

## Why two by two

Within an eligible cell let the early pair X be gaps one and two,
and Y the last two in their natural order. At least five gaps leave
one gap unused between them. Model each measured gap as its own
intercept plus its own coefficient times a common random pace plus
noise uncorrelated with pace and across the two ends. Allow any noise
dependence inside either pair, including shared independent click
marking errors. Then Cov(X,Y) has rank at most one and determinant
zero. If each call has a random overall shift and a linear tilt in
gap index instead, this determinant is the determinant of the shift
and tilt covariance, nonnegative and positive for a full-rank pair.

For n rows calculate the sample cross-covariance matrix C with n−1
denominators, in ms². Score (n−1)/(n−2) times det(C), in ms⁴.
This removes the finite-sample factor for independent identically
distributed rows. Check with products of signed triangle areas over
triples. No assumption that actual repeated whales or calls are
independent. Mixtures, nonlinear pace effects and labels selected on
the very same gaps may all violate the rank-one model. A positive
estimate alone would not prove tilt, identity or clock control.

## Eligibility and decision

Use [S02](../../SOURCES.md#s02-pacific-codas) Hersh, Gero, Rendell,
Cantor, Weilgart and colleagues including Pacific archive and field
teams. [OSF v2](https://osf.io/download/9hwmj/?version=2) SHA-256
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Separate terms unclear, no redistribution. No S19 or S20 copies.
Keep 6–10 clicks, complete ISO date with matching year, nonmissing
grpvar and coda_type (omit blank and #N/A), all nclicks−1 printed
gaps at least 15 ms. Ignore padding and duration. Leave coda_number
as text and do not infer time order. Drop [#3399 coarse rows](../pacific-steps/coarse.py):
June 1992 through April 1993 with every used gap strictly within .051 ms
of a multiple of 5 ms. No removal based on a cell’s mean shape.

Group by date, grpvar, coda_type and click count, at least ten calls
as in #2955. Average raw cell scores within each date then dates
equally. Report each cell size and score by date without locations,
date scores, median across dates and the largest absolute date.
Draw dates with replacement at original count 10,000 times (NumPy
PCG64 seed 3523 on sorted dates, linear 2.5 and 97.5 percentiles).
Retain a candidate positive contrast only with at least ten dates,
a positive lower endpoint, positive median date and positive mean
after each single date and year deletion. An upper endpoint below zero
opposes the direction. Otherwise unresolved. Report row influence
by removing each single call in turn without changing membership
of cells or weights (permit nine). As sensitivity, rebuild all cells
without grouping by type after the same row screen. Compute the same
summaries with the seed reset. Do not substitute this for the primary.

Check null, tilt and reversed examples and verify the main cell
determinants independently in integer arithmetic. Include the
derivation and limits. Run
`python3 -I experiments/pace-tetrad/analysis.py pacific_coda_data.csv`.
