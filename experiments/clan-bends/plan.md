# Do seven- and eight-click calls quicken then slow across Pacific clans?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory external-table check

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
proposes this test after seeing an excess in the Gulf and Pacific
Islands and little in Dominica EC2. A positive excess over mixed gaps
at both lengths within each eligible clan would separate generality
from a result carried by a few catalogues. The new comparison uses
none of the Gulf, Pacific Islands seafloor or Dominica panels of
[#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808)
or [#5845](https://github.com/DenisSergeevitch/whales2human/pull/5845).
These S02 calls are nevertheless spent on cadence, timing and other
patterns including [#1374](../../theories/current/inner-clock.md).
Clan names, counts over all lengths and earlier results are known.
No reserved sample, training, prediction, assigned whale, recipient,
behavior or progress claim. Clan labels describe the archive.

## Roster and test

Use Hersh, Gero, Rendell, Cantor, Weilgart and colleagues’ [S02](../../SOURCES.md#s02-pacific-codas)
v2 from [OSF](https://osf.io/download/9hwmj/?version=2), SHA-256
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Credit the Pacific field and archive teams. Separate data terms are
unclear. Publish only aggregates. No S19 or S20 copies. No clock joins.
Keep rows with nclicks seven or eight, complete ISO date agreeing
with year, clan and coda_type neither blank nor #N/A. Keep coda_number
as text. Require all n−1 used intervals at least 15 ms, ignore padding
and reported duration. Remove coarse rows per [#3399](../pacific-steps/coarse.py):
June 1992 through April 1993 with every positive interval within
strictly .051 ms of a multiple of 5 ms. As a check, restore those rows.
Keep possible repeated calls on the same date together.

Copy [turn.py](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/turn.py).
Gaps strictly decrease then strictly increase with an interior minimum,
max ≥ 1.25 min. Score observed fractions using printed decimals. For
the control divide gaps by their geometric mean within call. Draw each
position independently with replacement from that position in calls of
the same length and clan. Compute the expected fraction by counting
increasing chains outwards from each possible minimum, subtracting
cases where both outer ends are below 1.25 times the minimum. Check
against small exhaustive tables and independent direct simulation.
Also report the exact expectation when additionally keeping type,
weighted by calls. This stricter descriptive control can condition on
the shape itself because type was assigned from timing.

## Decision and uncertainty

Apply the 100 calls and five dates gate **at each length**. A clan
enters the primary comparison if both qualify. It passes only if both
observed minus expected differences have positive 95% lower endpoints.
Also show each qualifying length on its own. Because the parent wording
permits a pooled gate, separately count clans with 100 across lengths
and five dates in union, requiring both lengths to pass there too.
Missing lengths count as unassessed. If at least half of assessed clans
miss, the breadth criterion fails, otherwise report how many passed.
Require two assessable clans for a breadth verdict. A miss may reflect
uncertainty. No simultaneous error-rate or species-wide claim.

For each clan and length with at least two dates draw whole dates
uniformly with replacement, as many as observed, pooling calls and
remixing the resampled panel. Use 2,000 repeats and 4,096 simulated
mixed calls per repeat. Report linear 2.5 and 97.5 percentiles of
differences. Use NumPy PCG64 seed 5808 independently per panel,
dates sorted then source order. Check Monte Carlo sensitivity by
repeating with seed 15808. If pass decisions differ flag the group
as unresolved. Also report every date's counts and the omission of
the largest by rows (first date on ties), recalculating expectation.
Use the same decisions with coarse rows restored. These are finite
checks, dates may share callers and effort. Run
`python3 -I experiments/clan-bends/analysis.py pacific_coda_data.csv`.
