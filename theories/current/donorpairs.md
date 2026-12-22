# With donor area and year matched, clan labels improved opening forecasts on 39 of 44 dates

T-690 · [#690](https://github.com/DenisSergeevitch/whales2human/pull/690) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan af345fd](https://github.com/weals-theater/whales2human/commit/af345fd605d6259486cbf2c3e386cc4e58bffa5b) · [Replay](../../experiments/README.md#matched-donor-areas-and-years) · [Independent code](../../experiments/donorpairs_check.py)

**Matching donor area and year left a .912 bit advantage per call
for the same catalogue clan.** The archival result survives this
specific challenge. Independent assignment remains essential.
Clans can be defined using repertoire, including these very calls.

## What could have explained the previous result?

In [#680](https://github.com/DenisSergeevitch/whales2human/pull/680)
the same clan elsewhere beat local other clans by 1.074 bits. Even
after shuffling target labels on eligible cells, the first library
retained an advantage. Different survey years, recording conditions
and locations could have favored one reference set. We saw that
result before planning this challenge. Here both sets come from
the **same earlier year and same outside area**. These are reused
data. The change in target set prevents direct attribution of the
difference between the two gains to matching.

We rebuilt the 20 targets in [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas).
Of 24,237 rows, remove 36 invalid dates, 682 missing labels, 7,326
insufficient openings and 119 calls from cells smaller than 20.
The 24,201 rows with valid dates have unique `(date, grpvar, coda_number)`
keys across 256 dates. We use the year from `date`. On CSV line 19264
this gives 1986 while `year` says 1987. The 1986 cell has one call
and falls below the 20-call minimum. Of 64 remaining area × clan × year
cells, 20 had both earlier reference types required in #680.
We kept 16 of these, covering six clans and 5,861 of 7,347 calls.
The other 1,486 lacked an earlier outside area-year with both arms.

Given target area, clan and year, forecast three successive changes
in the first four gaps. Ratios below .90, .90 through 1.10 inclusive
and above 1.10 define 27 shapes. Type and final count are hidden,
unlike the within-type analysis in
[#659](https://github.com/DenisSergeevitch/whales2human/pull/659).
The horizon is a masked opening known to reach five clicks. No
identification of callers, listeners, echoes or hearing is possible.

## Comparison and tests

For each matched donor area-year compare the target clan, the other
clans and their union. Use k calls, the smaller arm capped at 200.
Here k ranged from 20 to 200. For a shape appearing j times in the
library, its loss is −log2((j+.5)/(k+13.5)). Average over all k-subsets
using the hypergeometric count probabilities. Average donor area-years
equally per call, then calls per date and finally dates equally.

| Panel | Dates | Calls | Same | Other | Union | Other minus same |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | 44 | 5,861 | 4.3973 | 5.3095 | 4.8415 | .9123 |
| Drop GAL targets | 16 | 4,801 | 4.1293 | 5.4797 | 4.7555 | 1.3505 |
| Latest eligible donor year | 44 | 5,861 | 4.4054 | 5.4073 | 4.8560 | 1.0018 |

The plan required .02 bits and a positive gain over the union.
Gains against other clans were positive on 39 dates. The five losses
were 1995-04-29/30 and 2014-01-19, 05-14 and 05-15. On 1995-04-30
seven calls averaged 5.359 vs 4.362. On CSV line 10146 the clan
estimate cost 6.882 vs 3.063 bits. Line 22984 favored clan .712
to 5.248. The script prints every date and donor match.

Ten thousand paired date resamples gave 95% limits [.672, 1.157]
against other clans and [.308, .583] against the union. Dropping a
target date gave gains of .858 to .957 against other clans, dropping
a donor area-year gave .844 to 1.095. The latter comparison can lose
targets without a remaining match. Exchanging the two loss columns
as a block within each of 12 donor area-years, only **2 of 4,096**
assignments did at least as well. This assumes symmetric contributions.
Different blocks can share targets, and exchangeability is uncertain.
Each forecast uses only earlier years. Some target dates also supply
donors for later forecasts. Date intervals condition on fixed donor
histories and may be too narrow given this reuse or repeated animals
and recording protocols.

A second implementation used adjacent hypergeometric probability
ratios and checked all 27,594 comparisons and every sign assignment.
No rule changed after scoring. A decisive extension would assign clans
from separate surveys, withhold the target repertoires and balance
recording protocols within each donor area-year.

## Post hoc exploratory check without the target type

We asked whether the advantage depends on finding other codas of
the **same catalogue type**. This check was chosen after the original
result and screened alongside other exploratory questions. It reuses
the [S02 archive](../../SOURCES.md#s02-pacific-codas). We kept the
original eligibility rules for targets, required known coda_type,
and removed that type and unclassified calls from every historical
library. We reapplied the 20-call floor to each area × year × clan
donor cell before matching. Knowing the target type for exclusion
makes this a retrospective sensitivity check.

Of 5,861 calls, 5,755 remained on 44 dates, spanning 65 target types.
Across 12 donor area-years the same-clan loss was **4.5154** bits,
other clans 5.3246 and the union 4.9286. The difference was positive
on 39 dates. The mean gain of .8092 bits had a conditional 95% interval
[.5834, 1.0466] from 10,000 paired date resamples. It ranged from
.7500 to .8514 dropping a target date and .7466 to .9856 dropping
a donor area-year. On CSV line 3056 the same clan cost 4.7593 more
bits. On line 22754 it saved 4.7741.

A [separate recurrence](../../experiments/donorpairs_typeban_check.py)
rebuilt 26,465 call × donor comparisons and reproduced the means
and win count. Matching type alone cannot account for this secondary
result. Related types and the use of repertoire to define clans
remain possible explanations. The original comparison stands.

## Other target dates in the same archive

[Transfer plan, 1a0cdc8](https://github.com/weals-theater/whales2human/commit/1a0cdc8c38eee4ae2a3834da359ef2549ed695a0)
· [Independent check](../../experiments/donorpairs_transfer_check.py)

The same clan still scores better after type exclusion on other
targets, **all of which have been used as donors before**. This
comparison does not isolate the effect of excluding a type.
We planned this exploratory extension after seeing the earlier
result. We found no second archive with compatible clan, type,
geography and click intervals.

We removed all 59 target dates in [#680](https://github.com/DenisSergeevitch/whales2human/pull/680)
and all 102 dates in this study's original matched donor blocks.
With 19 dates in both sets, that excludes 142 unique dates as targets.
Of 1,571 known-type calls on 43 remaining candidate dates with earlier
same-clan history outside the area, 1,481 on 33 dates survived the minimum
of 20 calls per target area, year and clan. All found at least one
earlier outside area-year after removing unknown types and the
target's own type and requiring 20 per retained donor clan. Earlier
local data are no longer required. These are 16 cells in 12 areas,
3 clans, 58 types and 12 reused donor blocks.

Replaying the seeded sampling in #680 shows **33/33 dates and
1,481/1,481 calls** were sampled as same-clan donors and in the
pooled arm there. Three of these dates and 328 calls also supplied
its local comparison. No date from the new targets supplies a
reference here. These are changed roles within one archive, with
the same repertoire-derived labels and possible repeated groups.

| Mean loss in bits by date | Same clan | Other clans | Their union |
| --- | ---: | ---: | ---: |
| 33 dates, 1992–2013 | 4.779952 | 5.109124 | 5.004397 |

The same clan wins on 25 dates. The .329172-bit gain over other
clans has a conditional 95% interval of [.017514, .597850] from
10,000 paired date resamples. It stays positive when omitting one
date (.288 to .424), one donor block (.206 to .416), or one target
clan (.092 to .541). Gain over the equal-sized union is .224445.
An independent calculation using rational probability recurrences
agrees on all 6,816 comparisons. The transfer clears the planned
thresholds, though it is smaller than the previous .809 bits.
Dates within a campaign and repeatedly used donors can make this
interval too narrow. In an additional **post hoc** check we resampled
the 16 whole target area-years 10,000 times, keeping equal weights
per date in each resample. This gives [−.071, .636] bits, including
zero. The result is sensitive to how uncertainty is counted.

On 22 October 1992 the same-clan library costs 6.263 bits against
3.550. CSV line 12938 costs 7.3155 extra bits and line 13068 on
that very date saves 4.4601. Type exclusion uses the completed call
and clan assignment may itself reflect its repertoire. A genuine
external test needs independently labelled groups on other recordings.
No claim about the next action of another animal follows.
