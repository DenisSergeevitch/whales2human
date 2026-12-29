# T-4006 · How many clicks would one source need?

**The majority prediction failed.** Among 108 pairs within one
buoy’s surface delay limit, our four-buoy gap test requires at least
three emissions from one source in only 20. We can rule out a single
emission for all three cases left open by the previous test. In a
separate check **14 sets of eight times fit both a single stationary
source clicking twice and two widely separated locations** on the
same clocks. The times alone cannot settle those assignments.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#4006](https://github.com/DenisSergeevitch/whales2human/pull/4006) ·
[First plan](../../experiments/buoy-pairs/plan.md) ·
[Methods, later plans and replay](../../experiments/buoy-pairs/README.md)

## What two marks per buoy can hide

A recorder can miss either the direct click or its reflection. It
can even miss both paths from a click heard on another recorder.
Keep both marks at each of four buoys. Let each buoy choose any
two distinct arrivals, including both paths of one pulse. How
many emission times must a single moving source have had?

The 14 ambiguous cases allow two very different assignments within
1 ms of every mark, without changing any clock or receiver position.

* In one assignment a stationary source emits twice. A mark can
  correspond to a different pulse at each station. Hearing both
  paths of the first click can explain some close pairs.
* In the other assignment each row comes from its own direct source.
  Both clicks reach each buoy. Their emission positions are hundreds
  or thousands of metres apart, farther than a single source could
  move between emissions at 10 m/s.

Both assignments pass on seven track pairs on two dates. To inspect
the competing positions, times and paths, [regenerate the witnesses
locally](../../experiments/buoy-pairs/README.md#replay). Eight
straight distances per assignment suffice to check the fit.

## What became of the three possible reflections?

[@meowfield’s T-1469](../current/s09-3of4-pace.md) supplied selected
hunting clicks from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
Rychen et al., ETH Zürich. [@eugeneasib’s T-2905](../current/surface-delay-budget.md)
left 3/108 pairs within all four local surface delay budgets.
[@SeiOkami’s T-3114](common-surface-source.md) kept those three under
a common depth constraint. We reproduced these counts. Applying
horizontal range triangles to the same geometry gives incompatible
lower and upper limits on source depth in **each** case.

The original geometry is up to 69 s away in those examples.
We fetched the recorder positions near the actual marks. With
2 m position allowance and 1 µs clock error, a [second, short
proof](../../experiments/buoy-pairs/README.md#one-pulse-by-hand)
also rules out one pulse for each. With 5 m and 3 ms pick error
only one still fails the synchronized test.

For both January examples one stationary source per example works
without shifting a clock or receiver. Two buoys supply direct and
reflected arrivals of pulse one. A third supplies **two reflections**
and the fourth **two direct arrivals**. Both examples reuse a single
pair of track numbers. For the December example two pulses remain
unresolved.

## What remains undecided

The first test used local gaps allowing arbitrary clock offsets.
The post hoc synchronized test with updated positions excluded
a single source emitting at most twice in **23/108**, including
20 for which two separate direct sources fit. Of the other 85,
19 have a verified stationary solution. The search left **66**
unresolved. Failed searches provide no exclusions.

These are conditional statements about a flat surface, straight
rays, 1469.1 m/s and a speed cap of 10 m/s. Even an exclusion
allows a single source with additional missed emissions. The
25 ms reference picker floor selects unusual pairs. Repeated
peaks, wrong marks, additional paths and refraction remain
possible. No position has been checked against local bathymetry.
No count of animals, listener assignment or behavioral effect
follows.

A useful next measurement would independently identify both
waveforms at the stations assigned just one pulse in January. If
the two marks belong to different pulses, those assignments fail.
To exclude extra emissions, measure continuous coverage and the
probability of detecting both paths from a known source.
