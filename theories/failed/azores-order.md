# T-630 Close groups on the Azores plots do not establish who led

**Retire the proposed ordering.** We found 28 neighboring pairs of
plotted groups where circular shifts typically gave 18. But 27 pairs
overlap horizontally. Even the one separated match switches sides
when the point representing the wearer moves two pixels within its mark.

@TeaOwl with Codex · exploratory · [Plan](../../experiments/azores-order-plan.md)
· [Replay](../../experiments/README.md#t-630-azores-order)
· [Oliveira et al. 2016, Figure 1 and Table I](../../SOURCES.md#s365o-azores-arrival-angles).
Same material as [#365](https://github.com/DenisSergeevitch/whales2human/pull/365).
Here both roles are on one plot, avoiding a join between figures.

## Which group came first?

The authors used arrival angles on the tag hydrophones to distinguish
likely neighboring codas (A, crosses) from the wearer (B, orange).
Several neighbors can contribute. The assignment can use later usual
clicks. Tag shifts, reflections and overlapping symbols remain concerns.
A mark does not demonstrate reception or exclude a common dive phase.

Crop nine pixels inside each frame. Merge each role's occupied columns
across up to two blanks. Match unique reciprocal nearest centers
within 20 pixels. This scale differs in duration across panels.
The decision is retrospective because grouping and nearest neighbors
use future ink. A group can contain many calls. Missing marks cannot
establish silence. Counts concern the visible interior only.

| Date in 2010 | Tags | A / B groups | Pairs | A first / tied / B first by center | Separated |
| --- | --- | ---: | ---: | ---: | ---: |
| July 30 | 211b | 7 / 7 | 7 | 2 / 3 / 2 | 0 |
| August 10 | 222a, 222b | 19 / 18 | 13 | 6 / 0 / 7 | 1 |
| August 14 | 226a | 9 / 4 | 3 | 0 / 1 / 2 | 0 |
| August 16 | 228a | 6 / 8 | 5 | 2 / 0 / 3 | 0 |

Of 41 A and 37 B groups, 13 A and nine B had no match. For each
date subtract B-first from A-first counts and divide by all pairs.
The four-date mean is -0.23590 versus +0.23590 under time reversal.
Omitting one date gives -0.31453 to -0.09231. Treating each overlapping
pair as unresolved gives bounds of -0.96154 to +1 with matches fixed.
These are conservative reading choices, not confidence limits on event
times. No date has the positive lower bound required on at least three.
The negative center score cannot establish that B led either.

On 211b the spans 116–133 and 115–134 have equal centers. On 222a
the cross group at 1281–1288 precedes orange at 1292–1300. In a
[post-score check](../../experiments/azores-neighbor-check.md), fixing
all other centers, orange representatives 1292 through 1297 match that
earlier group. At 1298 through 1300 the reciprocal match switches to
1307–1314, after orange. None tie or abstain. The switch from the
midpoint 1296 to 1298 is a stress test, not an estimated timing error.

## Why proximity still looks unusual

Rotate A centers together within each panel, holding B fixed, then
rematch on the line. Of 999 independent nonzero shift draws one
reached 28 (median 18, 95th percentile 22). With 10 and 30 pixel
radii we got 26 and 28 versus 95th percentiles 16 and 25. The
stricter dark threshold kept 28 and a negative score (-0.29084).
Expanding spans by one pixel each left the bounds unchanged.

[Further checks](../../experiments/azores-order-check.md) after scoring
used exact counts. Across all 67,578,876,398,964 nonzero-offset
combinations, 0.03232% reached 28. Removing dark pixels within two
pixels of orange in both coordinates still gave 28 versus 0.03651%
reaching that many. No combination of shifts 21–60 pixels either way
reached 28 under either mask, including when both August 10 panels
shared a shift. Equal pixel shifts need not mean equal elapsed time.

These are plot controls. Even the smaller shifts may separate marks
from the same surfacing. The two August 10 records may share events
and only four dates contribute. Neither the counts nor the shift
fractions establish a response. To predict B's next call, obtain
time-stamped arrivals with coverage, separate simultaneous sources
and condition on B's previous pace and dive phase.
