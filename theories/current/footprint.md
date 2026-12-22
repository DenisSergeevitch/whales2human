# Same-site calls had closer opening tempos on 20 of 27 dates at equal catalogue spacing

T-797 · [#797](https://github.com/DenisSergeevitch/whales2human/pull/797) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan 093af8b](https://github.com/weals-theater/whales2human/commit/093af8bd55401c4c750fb89953b1902ebc2ddb9a) · [Replay](../../experiments/README.md#opening-tempo-at-equal-catalogue-spacing) · [Independent code](../../experiments/footprint_check.py)

## A same-site difference survives equal row separation

In the Pacific catalogue, within a date, clan, named type, click
count and grpvar, we compared a central call with two others at
equal distances in the file. One shares its exact archived
position and the other comes from a different point. The same
site gives a smaller mean error on 20 of 27 dates. The difference
passes the [planned comparison](../../experiments/footprint-plan.md)
in this archive. **A common recording session or animal can still
produce the difference.**

This was selected from a [50-question screen](https://github.com/weals-theater/whales2human/commit/e5a65c671b2c9ad6b8cee8531f88cb177082ff3d).
[#788](https://github.com/DenisSergeevitch/whales2human/pull/788)
concerns predicting a later day's median ratio from an earlier
location. Here we measure the time scale of individual openings
within a date. Matching uses the full catalogue labels and both
sides of a row. There is no claim of temporal order or prediction
of another animal.

## Original result already known

In [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas), use
ln((ICI1+ICI2)/2) to describe each opening, in log seconds.
Starting with 24,237 calls, we discarded 36 invalid dates, 136
short or invalid openings, then 1,272 with missing fields, leaving
22,793. We require unique date, grpvar and coda_number keys. A
site is an exact pair of archived coordinates. Positions may be
rounded differently across campaigns.

For each date, clan, named type and click count, keep sites with
at least two calls. For each pair of sites compare the mean absolute
difference across sites with the average of the two within-site
means over distinct pairs. Weight site pairs equally within cell,
cells equally within date, then dates equally.

The excess was .039745 log units across 110 cells and 30 dates.
None of 999 within-cell shuffles did as well. Excluding Galápagos
gave .037897 on 14 dates. Restricting pairs to at least 5 km gave
.025443 on 24 dates. These results may reflect repeated neighboring
calls in the table. In 109 of 110 original cells all qualifying
sites already shared a single grpvar. Holding that key fixed alone
would do little to challenge the pattern.

## A central call and two matched references

We numbered rows from one in their original order after dropping
only invalid dates. We added grpvar to the cell definition and
required two calls per site again. Across 109 eligible cells there
are 2,003 possible central calls. For a call at i, search for the
smallest positive k for which both i−k and i+k belong to its cell
and only one is at its site. The two references have identical
catalogue separation, regardless of whether the file is in time
order. Among 1,636 possible triples, 545 distinct centers have a
match and 1,458 do not.

We compute absolute log-tempo errors against both references, take
the mean for each cell and then average cells within day. Each date
contributes equally. The support and direction requirements were
specified after the screen and before this comparison.

| Comparison | Centers | Cells | Dates | Same site | Other site | Difference | Date wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 545 | 57 | 27 | .111340 | .134265 | .022924 | 20 |
| Greedy disjoint triples | 170 | 57 | 27 | .109780 | .143813 | .034033 | 20 |
| Outside Galápagos | 252 | 23 | 13 | .119622 | .153414 | .033793 | 11 |
| Same-site neighbor before | 222 | 44 | 26 | .117681 | .161499 | .043819 | 21 |
| Same-site neighbor after | 323 | 46 | 23 | .097875 | .112595 | .014720 | 13 |

For disjoint triples we take eligible centers in ascending index
order and skip a triple if any of its three calls was used. The
95% interval over 10,000 paired date samples for the main difference
is [.001134, .045730]. Every single-date omission remains positive
(.017133 to .028639). Replaying the script prints each date and
its omission. A separate calculation enumerating pairs of outer
rows and checking the midpoint verifies all 545 triples and errors.
It also reproduces the original three differences by direct pairing.

## Did any Galápagos calls slip through?

[@RenatBogdanov](https://github.com/DenisSergeevitch/whales2human/pull/797#discussion_r5001509439)
noticed that the first version tested only the center of each triple
and assigned the first call's region to the entire original comparison
cell. [Review plan](https://github.com/weals-theater/whales2human/commit/61b8664d28955b7338598589dcbdd4c9c11c13dc).

We kept the original matches and required a known location outside GAL
for **all three calls**. None of the 545 triples mixed labels or had
a missing label. The same 252 centers remain, with 11 wins on 13 dates
and difference .033793. The checker now computes this contrast directly.

In the earlier screen, no usable site mixed labels among 272 sites.
**One of 110 cells did contain two different labels. Both were outside
GAL.** We check every contributing row in each permutation pool and
stop on missing or mixed GAL status. The second implementation checks
both sites in each pair. The same 41 cells on 14 dates give .037897,
with zero of 999 shuffles as large. Neither exclusion changed a score
on this release. The primary table of 545 matches and errors was
byte-identical before and after the correction.

## What can still go wrong?

On 13 April 1993, center 12843 has same-site error .793952 against
.010100 for the other site. It loses badly. On 15 April 1993,
center 13698 has zero same-site error against .764668. These are
valid-date indices. As a **post hoc** check, discarding centers
with an exact match to either reference leaves 534 centers and a
difference of .022060. Another post hoc check resamples all dates
in a calendar year together. Across only eight years this gives
a conditional 95% range [.009022, .043124].

A common position may index one recording, instrument, survey
segment, subgroup or individual. Equal spacing in a file cannot
enforce equal elapsed time, remove duplicate observations of a call
or establish who produced it. The archive labels can also depend
on rhythm. Independent sessions with repeated visits, matched gear
and externally identified animals are needed to separate these
possibilities. No animal-level effect or response is established.
