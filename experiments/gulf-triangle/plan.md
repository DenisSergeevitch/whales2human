# Can two Gulf click lists predict the alignment of a third pair?

T-996 follow-up - @ivanbaluta - 28 December 2026.
Exploratory timing audit. Plan before the new matches.

On 11 September 2002 three sperm whales carried tags in the Gulf
of Mexico. [T-996](../../theories/failed/gulf-tag-depth-clock.md)
joined depths to a plot. [T-1393](../../theories/failed/coda-1393.md)
changed printed starts and changed 145 of 1,840 windows.
[T-429 E2](../thirty/scores/e2.txt) found no clock on these three
pairs by matching eight consecutive gaps. Its strongest clusters
had 4, 8 and 6 runs for AB, AC and BC, and its original control
failed. We know those results, the file counts and the depth fits.

A copy can miss some clicks and include extra ones. If enough of
a train survives, several marks should still agree at one delay.
Can we select a coarse alignment using only times on two early
pairs, then predict the delay on the remaining pair much later?
Three separate fits need not agree. Matching nearly periodic trains,
shared dive timing or external pulses could make a wrong clock look
right. Even a repeatable arrival difference includes sound travel.

## One reused encounter, four schedules

Use only local clall.txt from the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supplement of Tiago A. Marques at f35af43, SWSS and WHOI field and
annotation teams. SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Separate terms unclear. No rows in Git. Treat the field reports,
all three lists, reannotations and the inferred
[LATTE](../../SOURCES.md#s344l-three-tag-distances) plot as the same
encounter. No independent dates. No use of depth, airgun marks,
raw sound, fitted path lengths or accelerometer data for matching.

Skip the header. Split on whitespace. Take field 2 (sss, finite
nonnegative seconds) for field 3 stripped of double quotes,
sw02_254a/b/c in letter order. Round to nearest microsecond, even
on ties. Expect 48449, 35533, 44602 rows. Sort, keep unique times.
Ignore the other fields. See [known faults](../../tools/known-faults.md).
A shared click can be on two lists. A missing mark says nothing
about silence. On each full list greedily retain the first mark
then the next at least 0.2 s from the last kept, to limit dense
runs and ensure at most one partner at any chosen short delay.

| Origin in seconds | A | B | C | Source |
| --- | ---: | ---: | ---: | --- |
| Field | 36840 | 37680 | 37980 | [S174G](../../SOURCES.md#s174g-gulf-trio), placement order assumed |
| Article | 36780 | 37680 | 38040 | [S400M](../../SOURCES.md#s400m-air-gun-timing) |
| Later A | 40140 | 37680 | 38040 | [S180C](../../SOURCES.md#s180c-gulf-clocks) as in T-996 |
| Depth fit | 40164 | 37731 | 38055 | [T-996 joint fit](../../theories/failed/gulf-tag-depth-clock.md#does-b-mainly-need-a-time-correction) |

Compare these exact alternatives. We cannot assume an attachment
minute is a file origin or resolve all possible rounding errors.
For ordered lists X,Y (AB, AC, BC) lag is X time minus Y time.
Its expected value is origin Y minus origin X. Search within
3 s inclusive of each distinct expected lag (one depth grid step).
Also test each centre displaced by -45, -15, +15 and +45 s.
These nearby controls keep both original rhythms and much local
activity. Collapse identical centres. Do not optimize the search
range. This is a choice among alternatives, not a blind global fit.

## Count repeated coincidences

1. Use elapsed seconds on **each** native list. Early [0,18000),
   late [21000,36000). The gap of 3000 s exceeds the largest
   difference between tag origins in any one schedule (2460 s).
   Both portions still share the encounter. Include any exposure
   periods. We test a measurement rule only.
2. Tile each portion of X from its lower bound in disjoint
   half-open 20 s blocks. Require the whole block inside the
   first-to-last retained extent of X. For every centre d, the
   whole block translated by -d and padded by 3 s must be inside
   Y's portion and its retained extent. Require at least 10 kept
   X marks. No activity requirement on Y. Keep the same eligible
   blocks for all alternatives on a pair. Report exclusions.
3. In a block form all differences X minus Y within each search
   band. Sort. A hit needs at least 10 differences in a closed
   interval of width 0.010 s. Use the interval with the most
   differences, starting at a difference, earliest start on ties.
   No requirement of consecutive marks. A block contributes at
   most one hit per centre. Take the median delay of its winning
   differences, averaging middle values for even counts throughout.
4. Count distinct 600 s bins of X with hits, aligned to native
   zero. Estimate the lag by the median of the within-bin medians
   of hit-block delays. A centre qualifies only with at least
   three occupied bins and **strictly** more bins than every
   other centre including shifts. A winning shift rejects the
   candidate schedules. On BC two schedules share one centre.
   Record the first hit by zero-based native block index and
   report the strongest rival even on a miss.

## Predict the omitted pair

Use early AB and AC to predict late BC as AC minus AB. Rotate to
predict late AC as AB plus BC and late AB as AC minus BC. Use
only the two early qualifying estimates for each prediction.
For each rotation the two winning centres must belong to one
common schedule. Require that schedule's centre to qualify on
the omitted late pair, with observed median within 1 s inclusive
of the prediction. Require all three rotations and the same
schedule throughout. One second is a coarse check against the
minute discrepancies. It cannot validate a 100 ms sample.
Report the predictions before reading the late choices.

Require at least 30 eligible blocks for every pair and portion.
With adequate blocks but no supported lag, report insufficient
timing anchors. A strong incompatible winner or failed closure
rejects transfer. Neither case identifies hardware drift.
Report how many bins remain when one occupied bin is dropped,
and repeat the full comparison with a 0.030 s width for changing
paths. This sensitivity cannot rescue a miss. The rotations share
marks and one date gives no population uncertainty.

## What could this study detect?

Before real scoring build artificial lists for each of the four
schedules. Use NumPy default_rng(2542002), reset for each schedule.
Create a shared train by cumulative sum of 60000 uniform integer
gaps in [500000,900000] microseconds inclusive. For tag j = 0,1,2
subtract its origin minus the smallest origin. Add 0, 125000,
-250000 microseconds respectively and independent integer jitter
in [-1000,1000] inclusive (one vector per tag in order, before
dropping marks). Drop negative times and zero-based indices i
with i mod 4 = j. Insert one extra mark 240000 microseconds
after each retained original with i mod 5 = 0. Use the same
thinning and split as above. Require all four recoveries with
the right schedule, else inconclusive. This is a dense positive
control with missing and interleaved clicks. It gives no power
bound for rare copies. Compare the real lists with every shifted
alternative, regardless of outcome.

Python 3.12 and NumPy 2.2.6. Run
`python -I experiments/gulf-triangle/run.py --control` then
`python -I experiments/gulf-triangle/run.py clall.txt`.
Check independently before review. No caller, listener or behavioral
forecast. A future check needs two or more known external arrivals
per tag with travel times and recording clock logs.
