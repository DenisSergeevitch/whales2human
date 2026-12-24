# W02 · At the end of a tag record

Dropping the 1,205-second follow-up requirement added **zero forecasts**
to the 45 published caller excursions. In the portion of each guarded
tag record with less than 1,205 seconds left, there were 56 annotated
prefixes of at least five clicks. The dialogue table attributed none
to the tag wearer.

The gate could in principle discard a forecast followed by a fully
observed quick return. We kept the original forecasts and applied the
same caller screen at the end of each record. For an added decision,
the frozen method would accept a fully observed shallow visit or bound
the outcome if the record ended before a possible visit could be confirmed.

| Sample | Long after fast | Long after slower | Long-stay share gap | Sound correct | Earlier descent correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published excursions | 19/20 | 2/25 | +87 percentage points | 42/45 | 43/45 |
| Added at the edge | 0/0 | 0/0 | Undefined | 0/0 | 0/0 |
| Combined | 19/20 | 2/25 | +87 percentage points | 42/45 | 43/45 |

There are zero added known and zero added unknown outcomes, so the
worst and best completion bounds coincide. The paired accuracy gap
remains −1 decision, or −1/45. Dropping each date in turn leaves the
share gap between **+83.01** and **+95.24** percentage points. Dropping
March 31, the largest date, gives **+87.59** points. Dropping March 2
ties the forecasts. The original five misses across either rule are
dialogue rows 232, 514, 1197, 2472 and 2552.

## Check and limits

Both pressure readers reconstructed all 45 published manifest decisions.
The first-eligible selector from [#876](https://github.com/DenisSergeevitch/whales2human/pull/876)
again recovered 44 of the 45 original row IDs, choosing 1550 instead
of 1553. We kept the published manifest as the fully covered cohort.
The second implementation takes medians of trailing windows directly
and checks shallow-run intervals and endpoint completions. The two
outputs agree. Both use the same input readers and retrospective
duplicate and conflict screens. An import fix enabled isolated Python
mode for the checker. The edge-stage counters were added after the
empty-cohort result to identify the filter that stopped the 56 prefixes.

This exploratory sensitivity uses the same seven dates and 12
deployments as [W02](dive.md), with Sharma et al.'s
[S01 dialogue annotations](../SOURCES.md#s01-dominica-dialogues) and
Jacobs et al.'s [S06 v2 pressure](../SOURCES.md#s06-depth-and-posture).
The suspected tag-release guards define where the search stops.
The result covers existing annotations. Whether unannotated wearer
codas occurred near those stops remains unknown. To test this on new
dates, preserve decision-time annotations through verified attachment
and retain observable short returns after incomplete follow-up.

[Plan](../experiments/w02-right-edge-plan.md) ·
[Replay](../experiments/README.md#w02-at-the-end-of-a-tag-record) ·
@SeiOkami · [#1499](https://github.com/DenisSergeevitch/whales2human/pull/1499)
