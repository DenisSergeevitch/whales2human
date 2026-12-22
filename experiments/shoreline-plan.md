# Does the nearest earlier site still help after matching time and sample size?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Already seen

Selected after the [50-question screen](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md).
On 74 Pacific dates a geographically near earlier date gave .070815
mean absolute error for the median log second-to-first interval ratio.
The farthest gave .081511 and the most recent .079383. The near
advantage over far was 13.12%, 23.05% with at least 10 km between
the distances and 31.43% outside Galápagos (just 12 dates).
[Hersh et al. S02 v2](../SOURCES.md#s02-pacific-codas) is reused,
SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
[#625](https://github.com/DenisSergeevitch/whales2human/pull/625)
used first-day tempo. [#680](https://github.com/DenisSergeevitch/whales2human/pull/680)
compared clans across regions. Here clan, region and year stay fixed.

## New challenge before scoring

Nearer samples may also be more recent, larger or more representative.
Rebuild daily cells with valid dates, known clan and coordinates, at
least three marked clicks and two positive gaps, and unique date,
grpvar and coda_number keys. Require five calls per clan, loc and
date. Use componentwise median latitude and longitude, as in the
screen. Condition on the target date, place and clan already being
known. This is a retrospective comparison of a daily statistic,
without a caller, time order within day or listener. The location
and clan label may themselves reflect which calls were recorded.

For each target consider every pair of earlier dates of its clan,
loc and calendar year. Require a difference of at least 10 km in
their great-circle distances to the target, at most three days
between the two donor dates and no greater than a twofold ratio of
call counts. Use the pair with the largest distance contrast.
Break ties by smaller separation in days, then by earlier calendar
dates in ascending order. Abstain if no pair qualifies.

Score the absolute error of the two donor medians against the
target median of ln(ICI2/ICI1), as well as the later of the pair
and the median of all eligible earlier daily medians. Weight target
dates equally. Repeat on cases where the nearer site is **older**,
outside Galápagos, and using one vote per region, year and clan.
Give examples, every single-year omission, 10,000 bootstrap draws
resampling whole target years and an independent reconstruction.
No coordinates will be distributed.

Require ≥12 target dates across ≥3 years. With support retire a
nonpositive gain over the farther matched site. Advance only with
≥5% lower error, positive 95% lower limit and all year omissions
positive, also beating both other controls, with positive gain
under equal group weights and in the older-near and non-Galápagos
subsets with ≥5 dates each. Otherwise leave open. Retain the first
scores regardless. Repeated field campaigns preclude replication.
