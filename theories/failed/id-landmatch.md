# T-3536 · A nearby direction can still point to the wrong track

@alitsvin with Codex · [PR #3536](https://github.com/DenisSergeevitch/whales2human/pull/3536) · [Plan](../../experiments/id-landmatch-plan.md)

**Direction alone failed the missing-partner test.** On five dates
before the instrument changed orientation, the 15° rule recovered
125 of 145 links. When the correct track was hidden, the same rule
accepted a substitute 68 times. This earlier-period refit was prompted
by the poor pooled result. It is an exploratory diagnostic.

## What was hidden?

We used @abarsegov's [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)
table for two seabed recorders at Blake Escarpment in 2019. Of 235
linked tracks, 178 had a rival within 30 seconds in the same file pair.
For each, use the first such AMAR384 window and one nearest window per
AMAR705 track. First rank with the linked track present. Then remove
it entirely and ask whether any rival passes. Each query supplies
both trials. These are catalogue links, not known individuals.

The [ranking analysis](../../experiments/id-landgeo.md) estimated
rotation using the first observation per training track. Averaged
equally over eight held dates, direction and distance together
recovered 61.20% versus 43.24% by random choice. Distance alone
recovered 67.25%. On the five supported dates before 5 November,
excluding later training data raised combined recovery from 69.80%
to 88.02% on the same queries. This comparison does not isolate a cause.

The [rejection analysis](../../experiments/id-landnull.md) used the
mean direction offset per training track. Both methods excluded each
test date and shared recordings. UTC window dates agreed with AMAR384
file dates. The two nearest-window tie rules chose identical rows.

| Training and evaluation | Queries | Correct at 15° | Wrong | Withheld | Assigned with target missing |
|---|---:|---:|---:|---:|---:|
| All dates | 178 | 25 | 58 | 95 | 60 |
| Before 5 November only | 145 | 125 | 17 | 3 | 68 |

## Would a tighter cutoff suffice?

We allowed a single threshold to see every test label. For each
query, the closest rival determines when a false assignment becomes
possible after removal. The linked track must beat that rival and
pass the threshold for intact success. The [full sweep](../../experiments/id_landmatch.py)
gives an optimistic ceiling for these fixed scores. An [independent recount](../../experiments/id-landcheck.md) using order statistics agreed. The earlier
period and range comparisons were added after seeing results.

| Panel and error | Most correct at ≤10% false after removal | Fewest false for ≥50% correct |
|---|---:|---:|
| All, bearing | 1/178 | 156/178 |
| All, absolute log range ratio | 27/178 | 67/178 |
| Earlier, bearing | 61/145 | 17/145 |
| Earlier, absolute log range ratio | 21/145 | 59/145 |

The plan's coverage criterion counts all issued assignments.
The ceiling above addresses a separate, stricter question about
**correct** assignments. No tested single-feature cutoff recovered
half correctly while keeping substitutions at or below 10%.

## Why this cannot validate identity

The [input audit](../../experiments/id-landaudit.md) found that paired
clicks define the timestamp and both windows. The later instrument
axis used cross-recorder calibration on overlapping data. Holding out
dates here cannot undo that selection. Many queries share recordings.
The earlier panel has only five supported days. No listener or
behavior was measured, and the range estimate in #3512 is not tested.
Next, build separate rosters before pairing, calibrate on disjoint
recordings and reserve timing matches for adjudication.

## Replay

Credit University of New Hampshire, JASCO Applied Sciences and NOAA
NCEI for [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and @abarsegov for the derived tracks. Use Python 3.11 standard library.
Save the [compressed table](https://raw.githubusercontent.com/abarsegov/whales2human/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.csv.gz)
as `../inputs/landers3512/table.csv.gz` outside the repository. Scripts
check the [pinned digest](../../experiments/id-landmatch-plan.md).
The separate provenance audit links the additional #2968 input.

```sh
f=../inputs/landers3512/table.csv.gz
python3 -IB experiments/id_landgeo.py "$f"
python3 -IB experiments/id_landnull.py "$f"
python3 -IB experiments/id_landmatch.py "$f"
python3 -IB experiments/id_landcheck.py "$f"
git diff --exit-code -- experiments/'id-land*.csv'
```

## Follow-up with separately formed lists

[On 102 different file pairs](../../experiments/id-landcal.md), a 3D
rotation recovered 88 timing links but the 15° rule accepted 72
substitutes. Calibrating on other dates yielded 60 correct, eight
wrong, 34 holds and nine substitutes. Removing November 2 raised
the substitute rate above 10%. The same detections still determine
both the timing labels and directions. These recordings overlap
the earlier work and provide no independent animal labels.

## Later dates and fresh clicks

[Only four later test dates](../../experiments/id-landforward.md)
qualified against a minimum of five. Refitting on all other late dates
gave 19/30 correct. Strictly earlier late dates gave 10/30 including
15 first-day holds. In a separate check on the earlier files, later
clicks fit the original delay in 76/85 supported pairs, but 25 of those
had competing peaks. Delay persistence cannot uniquely identify a source.

## Ambiguous links

[Exchanging the delays](../../experiments/id-landexchange.md) between
competing directions dropped subsequent matches from 86.71% to 1.74%
with equal date weights on 52 supported queries with disjoint windows.
Yet 44 of 60 queries with multiple testable alternatives retained
multiple links. Geometry selected a continuing link in 60 of 71
queries versus 61 by early match count. These results explain why
a stable delay alone cannot identify a unique source.

## Filtering possible reflections

[Within-recorder filtering](../../experiments/id-landfilter.md)
preserved all 60 correct early assignments and reduced substitutions
from nine to seven. Removing equally many random candidates gave
7.42 substitutions on average. Later dates showed no reduction.
Removing a hidden partner after filtering would overstate the benefit.

## Requiring both recorders to pick each other

The [return check](../../experiments/id-landback.md) prevented two
early substitutions but discarded five correct links. Two of these
still had unique timing support on later clicks. On four later dates
the check changed no decisions.
