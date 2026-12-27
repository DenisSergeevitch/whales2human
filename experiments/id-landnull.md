# Bearing often selects a rival even with the catalogue partner present

[Plan](id-landnull-plan.md) · [Code](id_landnull.py) · [Daily counts and omissions](id-landnull.csv)

**Failed.** With the catalogue partner present, the fixed 15° gate
correctly assigned 25/178 queries (14.0%). With that partner removed
it still assigned 60/178 (33.7%). Of those 60, 58 were already wrong
with the partner available. Only two formerly correct decisions
switched to a rival. The remaining 23 correct decisions became holds.

| Rivals | Queries | Correct | Wrong | Held | Precision | Coverage | Assigned after removal |
|---|---:|---:|---:|---:|---:|---:|---:|
| One | 100 | 17 | 24 | 59 | 41.5% | 41.0% | 26 |
| Two or more | 78 | 8 | 34 | 36 | 19.0% | 53.8% | 34 |
| All | 178 | 25 | 58 | 95 | 30.1% | 46.6% | 60 |

The table includes 235 tracks in 98 recording pairs on 12 dates.
Only eight dates contribute queries. Giving those dates equal weight
gives 16.1% correct coverage versus 27.3% assigned after removal.
Dropping any single evaluation day leaves the difference negative
(−24.2 to −13.3 percentage points pooled, −18.2 to −6.4 equally
weighted). On 2 November alone, 58 queries yield three correct and
21 wrong. Rotations fit on other days range from 17.3° to 30.1°.
A single rotation cannot model the instrument turn discussed in
the [parent plan](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/plan.md)
or range-dependent parallax. No correction was tuned.

**Selection matters.** The [table builder](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py)
links click patterns, enforces one-to-one pairing and keeps windows
with acceptable geometry on both sides. Its timestamp uses the median
matched time on 705, so even the choice of query on 384 depends on the
other recorder. Roster formation uses this joint time and known track
grouping. Only the final ranking uses bearing alone. The negative control
deletes a supplied link, with no verified physical absence, individual
identity or field error rate. A stronger test requires independently
time-stamped track inventories including unmatched detections.

## Replay

Credit @abarsegov for [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)
and the University of New Hampshire, JASCO Applied Sciences and NOAA
for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Keep the [pinned table](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.csv.gz)
outside the repository. Run
`python3 -IB experiments/id_landnull.py ../inputs/landers3512/table.csv.gz`.
The script checks its SHA256. A separate local recount using unit
complex vectors and chord distances matched each day's correct,
wrong and removed-partner totals. Blank rates lack denominators.
