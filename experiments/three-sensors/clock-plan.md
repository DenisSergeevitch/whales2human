# Do the other tracks challenge the example clocks?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Post hoc check. I have seen the heading fits, five pairs of opposite
orders in [models.py](models.py), all five fitted clock differences,
the T-3326 panel and earlier cross-array studies. I have not yet
computed the following exclusion intervals. Keep the examples
fixed in this test. The [initial measurement](plan.md) uses no
absolute time match and does not assume a literal 51 s correction.
That value centres a search with a known residual
([earlier study](../id-twoarrays.md)).

For each of the four file pairs take every T-3063 common minute
in the same files. Drop a minute if on either station the minute
touches the interval from 10 s before A to 10 s after B in any
of our cases there, using original sample marks. Use 384's minutes
and 705's corresponding windows at the nominal 51 s correction
as in the [plan](plan.md). Use the same T-4535 track filters,
ordered matching and double uniqueness as in the fit, but no
contrast or separation screen. The unit is now a matched link
in a minute. Do not count these as independent trials.

On the clocks printed on the files, let L be median arrival
on 705 minus arrival on 384, over the matching marks of that link.
This is −51 s minus the lag returned by T-4535's match().
A single clock difference C (705 minus 384) within the file pair,
level separation 281 m, c=1500 m/s, ±2 ms timing per arrival
and common direct sources imply |L−C| ≤ 281/1500 s + 4 ms.
A median of in-range differences must be in range. Intersect **all**
such intervals separately per file pair. Give the support before and
after each case. Require at least two different minutes per file
pair. Also try ±10 ms rather than ±2 ms per mark, and omit each
minute in turn. No bearing filter, estimated range or order
information enters this check.

Recover each proposed C by adding the clock residual in models.py
to the raw difference between the file times of A including
samples. For case 9 predict that C falls inside the intersection,
while the literal −51 s and C±1 s do not. Failure of any condition
leaves this check unsupported. Compare C±0.25 s too. Show all four
file pairs. Cases 1 and 3 share files. Their two proposed C values
need not coincide, since we fit individual episodes only. Report
their difference. A pass checks one necessary condition only.
No inference of a precise clock, calibration from an independent
instrument, correct arrival linkage or shared sound path follows.
If a frozen example fails, report it before any new construction.
