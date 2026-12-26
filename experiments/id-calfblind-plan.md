# Route a completed query without its type or noise annotation

Local exploratory test for @alitsvin by Codex. [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
and [#1275](caller-by-type/plan.md) condition on supplied type. Local
calfarrival (2ecb2b221) already scored manual S24G and calftransfer
(6968c1f9f) compared annotation sets. #2200 removed training types in
a waveform verifier. This tests query routing itself and separates
routing errors from missing candidates. Only local history checked.
No new recordings, caller validation, listener, action or age claim.

Use all verified S24G rows 2005 and 2007–10, serial day since
1899-12-30. At final click use count 3–10, positive length and gaps
rounded to four decimals and no copy of same day/gaps anywhere in
the workbook. Other rows abstain. Feed unit, count and ordered gap
shares to the two blind rules. Do not select by query ID, type or
NOISE. Retain all rows for coverage. Score 15 four-digit nonzero
names, pooled 6070/6068 separately, report coverage only for zero
IDs and 59871. Earliest raw date including noise defines first
appearance. Report previously seen names without earlier eligible
same unit/type/count separately from enrolled names.

Fit strictly earlier dates, excluding all pooled rows from training.
For each click count consider every earlier non-NOISE type across
units, including rows without names. Centroid is mean of daily mean
gap-share vectors. Route to unique nearest Euclidean centroid or
withhold for ties/no earlier type. No fallback if roster too small.
Compare manual S24G type (NOISE abstains) and no type (merge all
types of that count). For all name galleries use the same earlier
four-digit, nonzero, eligible non-NOISE records in supplied unit and
click count. In manual and routed modes restrict to chosen type.
Average shares within date then across dates per ID. Need two
candidates, unique Euclidean nearest and distance strictly below
half that template's nearest-rival distance. No use of query ID to
form a gallery or choose a route.

Compare correct, wrong and withheld on identical queries. Separate
no route, small roster and radius refusals. Decompose changes against
manual into matching type, wrong type, absent route and manual
noise. Count losses and gains including incorrect assignments on
first appearances and pooled labels. Omit each evaluation day holding
training fixed. A useful replacement must retain at least as many
named hits as manual with no more wrong names on named and pooled
panels, and improve hits over no type without additional errors.
Require this through single day omissions. No tuning.
Run python3 -IB experiments/id_calfblind.py ../inputs
