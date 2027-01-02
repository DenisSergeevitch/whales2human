# Can the same clicks look separated on one buoy and collide on another?

@ERuban, 2026-12-29 (+04). Agent-designed local plan before computing these contrasts.
**Exploratory**: known picker and table inventory, reused recordings and published
outcomes. No training, independent dates or biological forecasts. This tests a
prerequisite for interpreting avoidance of another track's next click: comparable
visibility near a collision. Tracks are local assignments, not identified whales.

## Inputs and clocks

Use only @meowfield's T-1469 [ordinary](../s09-3of4-pace-clicks.tsv) and
[zero-window](../s09-3of4-pace-zero-clicks.tsv) tables at `75c2b8536f49ab06435d2c097a913c2fbe3774ec`.
Take every listed row from first through last, not just scored windows; no extension
across table, wave, date, file, seg_start or ref. Group results by **listed date**:
ordinary Dec 24,29 2023 / Jan 4,11 2024; zero Dec 7,11 2023 / Jan 2,8 2024.
Keep waves together and report both tables; Jan 11 has a Rec-B merge warning.
Reuse is not replication. See [recording schedule](../s09-3of4-pace-plan.md).
Within each segment sort by t_rel_s then TSV line. Use integer microseconds
(nearest even), local arrival = reference time + tau in ms converted to us.
Blank tau stays missing. One track = one tid within segment. No invented zeros.

## Main contrast: missing side marks

Prediction point is retrospective: at the later **listed** reference click B,
given both reference times and track assignments, but using only offsets strictly
before each click on its own track. Not a real-time forecast of B, its emission,
its identity or its hearing. A is the earlier reference click. Take all distinct-track
pairs with B minus A in [75,1200] ms. Both need >=3 earlier complete rows,
last complete <=12 s ago, <4 consecutive preceding partials. These mimic permission
for a missing buoy in the [tracker](../s09_3of4_pace.py#L480-L555), not all its gates.
Per channel use the exact median of the last up to seven available prior offsets,
including partials where present. Project B minus A on each nonreference j as
reference difference + B median minus A median. Require both other nonreference
projections to have absolute value >=55 ms (before shifting) to isolate j.

Risk: absolute projection on j <=6 ms (one search half-width). Controls: apply
-30 or +30 ms to B's whole train relative to A on all clocks and repeat the 6 ms
criterion, retaining the original reference and isolation screens and histories.
No wrapping or new marks. These disjoint windows preserve intervals, keep other
projections >=25 ms apart and leave >=45 ms on the reference. Pool both shifts
by cases; also show separately. They do not reproduce detection on shifted audio.

Primary score: proportion of pairs missing either mark on j, risk minus controls.
Expect at least +5 percentage points (practical cutoff), >=40 risk pairs, >=3
dates with both arms and positive pooled difference after deleting any one date;
otherwise retire this prediction here. Report pooled and equal supported-date
means, leave-one-date-out range, and both panels. Secondary competitor: assignments
coalesce instead of disappearing. Count both present with local gap <=1 ms in
absolute value, plus exact ties, over **all** cases; shift the observed gap too.
Count missing on either of the other two sides as a poor-quality comparison.

Challenges, not new gates: within (segment, ordered tids, j) with both arms,
weight each stratum by its risk count. Greedily avoid reusing either click across
all arms in increasing (B time, A time, channel) within segment. Also restrict to
pairs with a measured gap < -32.002 ms on at least one of the two other sides,
so even after either shift the order opposes the reference with >2.002 ms margin.
Report counts; no click-level significance or causal claim. A reversal rules out
a direct sound-triggered reply in either direction only for correctly matched
fastest arrivals, stationary geometry, metric travel and <=1.001 ms error per mark.

## Positive control and cost of changing reference

The [picker](../s09_3of4_pace.py#L469) requires >=25 ms between reference peaks.
Among **all** cross-track pairs within 100 ms on that clock, count absolute gaps
<25 ms before and after shifting the higher numeric tid by -50 and +50 ms per
track pair. The shifted counts need no edge correction for this finite-list
stress test (every qualifying original gap is <75 ms). They are not latent counts.
For all cross-track pairs within 1.2 s on reference, count side gaps <25 ms
among jointly available side observations; one pair may appear on multiple sides.

Hold exactly the complete rows fixed. For each segment and buoy separately,
what is the minimum number of those timestamps we must drop to impose the same
>=25 ms spacing? Take earliest feasible marks in sorted local order, including
same-track constraints. Repeat allowing each mark to move by up to 1.001 ms,
then 6 ms either way (sensitivity, not calibrated errors); place each accepted
mark as early as possible within its interval. Verify with separate optimization.
Report actual reference, each alternative and sum of segment-wise **best**
alternatives. This bounds incompatibility of listed marks, not loss on re-tracking.
A gap tied to the picker is not evidence of turn taking. If the contrast fails,
keep that outcome separate from these deterministic measurement checks.
