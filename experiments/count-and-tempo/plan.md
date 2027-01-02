# Does it help to keep count and tempo together?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

[@lebedevilya’s #5076](../../theories/current/first-gap-duration-predictability.md)
reports that tempo and count often trade off and proposes forecasting
both. [#5491](../opening-gap-all-starts/README.md) scores a linear
forecast of seconds left at click two after @loglapa’s #5078 audit.
What would it cost to forecast count and tempo separately, even with
the correct training marginals? Test distributions on later Pacific
dates. The parent results, table coverage and several timing analyses
on these dates are known. These are spent annotations. New tag data
with verified boundaries and callers are still needed.

## Records and time of prediction

[S02](../../SOURCES.md#s02-pacific-codas) by Hersh, Gero, Rendell, Cantor,
Weilgart and Pacific field and archive teams, [OSF v2](https://osf.io/download/9hwmj/?version=2),
SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Use the seven named clans separately. Require a full ISO date consistent
with year and known grpvar. Omit all 21 coarse dates of @sergey-nechaev’s
[#3399](../pacific-steps/README.md) as listed by #5491. Require at least
two clicks, all nclicks−1 intervals recorded and positive, first gap ≥15 ms.
Keep one of identical used gap sequences within date and clan. Sum gaps
directly, ignore duration, type, row order, padding and coda_number.
Coordinates and rows stay with the archive.

Within clan sort distinct dates. Merge any overlapping date spans of
the same or different grpvar labels, including touching endpoints.
Train once on the first floor(two thirds) of these disjoint blocks
and test on every later block. Require at least two blocks in each
part per clan. Fewer blocks leave the broad prediction unsupported.
Clans share years, places and recording practices. A whole coda and
clan have already been identified. The forecast uses only clan and
the first observed interval at click two after this screening.
No real-time, speaker, listener or communication inference.

## The two forecasts have identical marginals

From each training row count C clicks still to come and for positive
C compute M, their mean interval in seconds starting at click two.
Then R, the seconds remaining, is C times M, zero for C = 0.
Within clan cut first gaps at nine training deciles (nearest rank,
ceiling, ties to lower bin). For each test opening take the empirical
distribution of R over all training rows in its bin equally, nearest
occupied bin in index if empty, lower first. This preserves pairing.
For the competitor keep the same mass on stopping and take **all**
ordered pairs with replacement among continuing rows in that bin,
C from the first and M from the second. Neither uses the test count.
Also score the intact forecast ignoring the opening, and repeat with
20 bins as a check on dependence caused by broad bins.

## Decision

Score each forecast of R by continuous ranked probability score (CRPS)
in seconds, E|X−R| minus half E|X−X′| for independent forecast draws.
Smaller wins. Average rows within block then blocks within clan then
clans equally. Ask for lower loss with pairing in at least five of
seven clans and pooled loss at least 1% lower than the product both
overall and after dropping each clan separately, using ten bins.
Otherwise retire this broad advantage. The 1% floor rules out merely
numerical gains. Show 95% percentile intervals for relative gain
within each clan from 5,000 draws of test blocks with replacement,
NumPy PCG64 seed 5076 reset per clan and linear endpoints, conditional
on training. Dependence across dates can narrow them. Show the
secondary change in mean forecast squared error. Check the score
independently by integrating the step CDF and verify a synthetic
case where independence breaks a perfect cancellation.

Run Python 3.12 with NumPy from the root using
`python3 -I experiments/count-and-tempo/analysis.py pacific_coda_data.csv`.
