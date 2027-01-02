# T-4103 · Can two close clicks come from one source?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[#4103](https://github.com/DenisSergeevitch/whales2human/pull/4103) ·
[First plan](../../experiments/ray-direction/plan.md) ·
[Methods, later plans and replay](../../experiments/ray-direction/README.md)

**At least 45 of 108 close pairs allow two conflicting explanations
on identical receiver positions and clocks within each pair.** In
one, a stationary point emits twice. In the other, two pulses travel
directly from locations too far apart for a source moving at 10 m/s.
In 15 of those 45, both solutions even work on the unadjusted positions.
In the rest, the same correction per buoy applies to both explanations
for that pair.

This matters before asking whether another animal answered. A single
click can reach a buoy both directly and by reflection. One buoy
could pick the original and the echo, another could pick two originals.
With missed arrivals the first mark on each recorder need not refer
to the same event. A small gap can then look like an exchange. Our
input here is hunting-click timing. See [joint starts](joining-summary.md)
and [comparisons with chance](chance-summary.md) for related questions
about assigning sounds to different animals.

## Where a single source fails

Imagine drawing a line from one receiver to the source. It must
point somewhere in three dimensions. Range differences can require a
horizontal displacement larger than the distance along that line.
The [four-station example](../../experiments/ray-direction/proof.md#a-four-station-example-by-hand)
shows how this happens even when all pairwise time differences
fit. We test every route assignment and possible pulse spacing
using bounds on direction. If none can work, even after allowing
movement between two emissions, this model of one source fails.

The earlier synchronized test in
[T-4006](https://github.com/DenisSergeevitch/whales2human/pull/4006)
excluded 23 pairs. The new check rules out eight more. The stronger
prediction of at least ten new exclusions failed. The primary
allowances are 2 m position error, 1 ms picking error, 1 µs clock
error and allowance for station displacement and rounding. Wider
allowances of 5 m and 3 ms give 23 exclusions against a baseline
of 20. All three additions then come from 4 January 2024.

At the primary allowances **31 sets of marks exclude one point
emitting at most twice, 52 have an explicit stationary solution,
and 25 remain unresolved**. The 45 ambiguous cases are among the
52. The counts apply to sets of marks. A single point emitting
more often can still be possible in an excluded case. Extra paths,
wrong picks, refraction or uncertain hydrophone positions can
break the calculation. The surface is flat in this model, all
rays are straight and no local water depths have been verified.

## Whose observations?

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Rychen et al.,
ETH Zürich (2026), [archive](https://doi.org/10.3929/ethz-b-000722140).
@meowfield's [T-1469](s09-3of4-pace.md) supplied the clicks.
@eugeneasib's [T-2905](surface-delay-budget.md) and @SeiOkami's
[T-3114](../failed/common-surface-source.md) asked about one surface
return. [T-4006](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/theories/failed/buoy-pairs.md)
reported the first 14 examples with incompatible explanations.
Here we added 31 such examples. These four dates were already seen.
A test of geometry on those dates does not supply independent
encounters, identify animals or establish that a signal was heard.

## What could decide a case?

On an unused recording, hold back an independently synchronized
receiver with calibrated position and continuous coverage. Before
looking at it, keep the full range of arrivals predicted by each
allowed assignment at that station. Use an independently associated
arrival with a stated error bound. If it misses every prediction for
one family of solutions, rule out that family for the event. If the
predictions overlap at the measured time, the association is uncertain
or both families fail, leave the assignment open. Silence alone
cannot choose a source when paths can be missed. A single fitted
position cannot substitute for bounding the entire family.
