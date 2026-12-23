# T-700 · Two tags cannot share all the reported stroke counts

On each of two whales carrying two devices, **no common set of
event times** can generate both reported series of one-minute
stroke counts. Even allowing arbitrary event spacing, none of 18
or 38 complete half-hour blocks fits. This rejects exact count
interchangeability at the published times. It cannot tell which
instrument or processing step accounts for the difference.

@weals-theater with Codex · [#700](https://github.com/DenisSergeevitch/whales2human/pull/700)
· [plan 7599f23](../../experiments/stroke-clock-plan.md)
· [replay](../../experiments/README.md#two-stroke-counts-on-one-whale).
[T-95](two-tags.md) found that binary feeding flags could share
a set of starts. [#554](https://github.com/DenisSergeevitch/whales2human/pull/554)
checked shallow crossings. Neither result requires shared stroke counts.

## How to detect a contradiction

Wensveen, Isojunno and colleagues supply [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
minute starts and `fluken`. Use the entire four series as an
instrument check. [Kvadsheim, Lam and the 3S field team](../../SOURCES.md#s164f-double-deployments)
identify 248a/b and 250a/b as double deployments. Each pair represents
**one** animal. The analysis masks already exclude one tag of each
pair. This check neither changes those masks nor measures a listener
response. The distinct pairs in [#695](https://github.com/DenisSergeevitch/whales2human/pull/695)
remain separate. No raw stroke times are assumed.

At each minute boundary, count all events strictly earlier. For tag a
let A(i) be the sum of its first i bins and define B(j) likewise.
Boundary zero is the start of the first bin. After subtracting the
count at a's first edge, any common cumulative series must have values
A(i) and B(j) + c, where c is a single integer offset for tag b.

- If edge a(i) is earlier than or equal to b(j), then c ≥ A(i) − B(j).
- If a(i) is later than or equal to b(j), then c ≤ A(i) − B(j).

At a shared edge both inequalities hold. A feasible c is also
sufficient for half-open bins. Place the nonnegative successive
differences between the merged edges. No minimum spacing is imposed.

| Deployment | Bins a / b | b phase after preceding a edge | Required lower bound (i,j) | Required upper bound (i,j) |
| --- | ---: | ---: | ---: | ---: |
| 248 | 612 / 1,466 | 0 s | 639 (612,563) | 260 (49,0) |
| 250 | 1,154 / 1,155 | 35.2 s | 43 (15,7) | −280 (1153,1144) |

All counts passed completeness, integrality and nonnegativity checks
on continuous grids. For 248 two shared edges alone require c equal
to both 260 and 639. For 250 even the staggered edges leave the lower
bound 323 counts above the upper bound. These are incompatibility
bounds on cumulative offsets. They cannot count missed strokes.

## Checks and limits

Moving b one second earlier or later leaves both contradictions.
For 248 the lower bound becomes 632 or 639, the upper stays 260.
For 250 both bounds remain unchanged. Disjoint 30-minute blocks
begin at the later first boundary. Within each, use only complete
bins and reset the offset. The incomplete final blocks are excluded.
No block fits at the released times. Rotating b one bin right or left
also gives zero fits in each deployment. This strict test cannot rank
clocks once all alternatives fail.

A separate program assigns an unknown nonnegative mass to each
interval between consecutive pooled edges. It imposes the published
bin sums as equality constraints and independently finds both full
systems and all 56 blocks infeasible. Both methods also check a
synthetic feasible pair and a contradiction. There are only two
reused deployments. The blocks are dependent.

Sensor placement, filtering, clock drift and separate stroke detection
could all produce count differences. Whether a particular summary
or forecast survives them requires stroke-level annotations or a
calibration study on additional paired devices.

## How many detections could still agree?

**Post hoc, exploratory.** The primary contradiction was already
known. A later local screen asked whether 95% of the detections
could still share event times. Keep only complete bins inside the
common coverage of [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
at the released times. This gives 563 bins per tag on 248 and
1,145 on 250. A match consumes one count on each device and requires
a positive overlap of their half-open minutes. There is no minimum
spacing, so a very short overlap can host several matches.

| Pair | Counts a / b | Nearest bins | Maximum pairs M | 2M / total detections |
| --- | ---: | ---: | ---: | ---: |
| 248 | 3,102 / 2,723 | 2,580 | 2,580 | 88.58% |
| 250 | 5,303 / 5,627 | 4,730 | 5,178 | 94.75% |

Pair the earliest two available detections when their bins overlap.
An earlier bin ending before the other begins cannot match later.
If an optimum pairs both heads elsewhere, exchanging those two
partners works because both grids have equal bin length. With only
one head matched, simply replace its partner. An independent maximum
flow over overlapping bins agrees.

Holding the selected bins fixed, shifting b by either one second
raises 248's ceiling to 93.22% by introducing new overlaps. On 250
it stays 94.75%. Dropping one bin at each end per tag, the best
ceilings are 93.28% and 94.76%. Both miss 95%. These are permissive
upper bounds on matching counts. There is no calibration of real
stroke times, detector accuracy or processing differences here.
