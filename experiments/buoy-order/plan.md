# Can the order at every receiver still rule out an acoustic reply?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory test on reused observations, before the new causal
calculations.** In [#68](../../theories/failed/s09-arrival-order.md)
@crimeacs showed that opposite arrival orders can exclude both
response directions. [#81](../../theories/current/two-tag-order.md)
by @gulldan compared a second start with a preceding click.
[#1462](../../theories/failed/s09-travel-bound.md) by @SeiOkami
used the spread of delays to bound travel time and warned that the
same events must be matched across receivers. Here the principal
cases have a **common order at all four receivers**. Can we exclude
the apparently available direction as well, without trusting a
single fitted pair of source locations?

We know the [#1469](https://github.com/DenisSergeevitch/whales2human/pull/1469)
marks and the selection totals from our
[#4006](https://github.com/DenisSergeevitch/whales2human/pull/4006).
Of 336 close pairs, 108 passed a short-delay filter there. In that
subset 74 had distinct direct-source fits under one search and
[#4103](https://github.com/DenisSergeevitch/whales2human/pull/4103)
excluded a single moving source in 31. These other questions and
their timing conventions motivated this test. All 336 enter the
new comparison, with no short-delay filter. Already used dates,
no independent sample or training. No changes to the earlier scores.

## Hypothesis

Call the row earlier at the reference buoy X and the other Y.
Test X prompting Y, and independently the reverse possibility.
We assume propagating information starts at emission of the
specified X pulse, must reach the emitter of the specified Y pulse
and can travel at most at the common sound speed c. Allow zero
response time. Any processing delay only tightens this necessary
condition. Movement of a recipient no faster than c after hearing
the cue cannot relax it. There is no identified animal, verified
caller, arrival at a listener or subsequent behavior. This is a
physical exclusion after both rows are known. Shared stimuli,
anticipation, earlier unmarked calls, reflections, chance encounters
and duplicate picks remain alternatives.

**Primary forecast.** Find at least one pair with (i) Y later
than X at every recorder even at the adverse ends of our direct
arrival intervals, (ii) an explicit verified fit to two direct
emissions and (iii) a direction-based rejection of X prompting
Y for *every* allowed direct fit. Fewer than one defeats the
forecast. The opposite direction is already excluded by the order.
Report separately whether the same outcome occurs on two dates,
survives dropping any one receiver or survives a reflection model.
An exclusion with no verified direct fit is a weaker diagnostic
and cannot pass the primary gate.

## Fixed sample and inputs

Use Rychen et al., ETH Zürich, [WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140)
(2026, CC BY 4.0), [S09](../../SOURCES.md#s09-whalesonic), the
T-1469 marks by @meowfield and the
[pinned T-4006 code](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs).
Use the local navigation arrays only, with the original data terms.
Do not export station or source coordinates, times, row numbers,
track identities, signals or examples using the original geometry.

Use the [four TSVs and checksums](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/plan.md#selection)
with prefix experiments/s09-3of4-pace-. In ordinary and zero-window
tables separately, group by wave, UTC date, file, segment start
and reference buoy. Keep is_3of4 = 0 with all four tau values.
Round t_rel_s times 10⁶ plus tau_ms times 1000 to integer
microseconds, ties even. Sort by reference time then source line.
Use every pair with reference gap in (0,40000] microseconds in
the same group and available geometry in the buoy TSV. Require
15,301 input rows, 1,786 incomplete, 13 pairs missing geometry
and 336 included. Omit and report missing navigation separately
if any. All dates in the earlier panel are in one reused sample,
including every simultaneous view. No significance test on pairs.

Follow the [navigation protocol](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/clocks-plan.md).
In each corresponding HDF5 file take track x,y,z from recorders A
through D in that order. Stack the twelve vectors in columns up to
the shortest length, store row order little-endian float64 bytes.
Require the following SHA-256 set for the seven available files
or its relevant subset. Match each sampled file to all its T-1469
position snapshots. At each local mark take segment start plus
the nearest integer second to the relative arrival on that receiver,
ties even. Use absolute depth, round positions to mm, centre
horizontally at first row's A. Choose each receiver's earlier local
sample as nominal. Allow its displacement between observations
rounded up to a whole mm, plus 1 mm for rounding, plus 2 m
position error. Include independent per-mark timing allowances
of 1 ms picking and 1 µs clock. Treat nearest-sample error as
contained in the 2 m scenario. The [data guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md)
does not establish these as hard joint bounds.

```text
950a6348cab0af74e117443d32bb5422ec3a0be277cf73293b1f54c9e481b9ea
fbd38b56d9587022f0976fa65a6e40e67361cd5ab0aeb723a9dfa2f4185123af
2dad46043da161e7ca2d76a38a968fdb2ebcc236c6213161142ace69b483980d
4db2fb44f9c436c489a9457890a0e7178589313009a4c0beafca5c124ec11b3d
71583bbe186b9085e0658c490379927eda4d20c49e6657d62bced378922180e1
d7a7b90e3295e07d74d4146934344a7eecfac9f81a5911b5c0be966a673f7cb9
403058329075f5789fc6203a1370e55d5db23ab8b22eac96429aa50089736a46
```

## Fixed test

Use constant c = 1469.1 m/s and direct straight paths. Each row
describes one emission and one correctly assigned arrival at each
buoy. Use all four choices of pivot buoy separately. For each
buoy i let W_i be the total position allowance plus c times the
time allowance, rounded up to whole mm. For an observed signed
time difference at one buoy or across two buoys bound the
corresponding nominal direct distance-equivalent difference
by c times the observed difference ± the sum of the two W
allowances. Round endpoints outward to whole mm. A negative
upper bound on Y minus X at any receiver already excludes X
prompting Y. Use strict positive lower bounds at all receivers
for the primary common-order gate.

For nominal pivot position P write R_X, R_Y for the ranges of the
two emission points, n_X, n_Y for unit directions from P to them
and g for a baseline from P to another receiver. A direct nominal
range difference δ for the same pulse satisfies

    g · n = −δ + (|g|² − δ²) / (2R).

Use [ordinary arrival-time geometry](https://doi.org/10.1088/0266-5611/30/3/035004).
We make no claim of priority for distance or bearing identities.
If Δ is an upper bound on the local Y minus X arrival difference
in distance units, causality requires

    Δ ≥ R_Y (1 − n_X · n_Y).

Also test the necessary squared form with q = 1/R,

    |n_Y − n_X|² ≤ 2 Δ (q_Y − q_X) + Δ² q_X q_Y.

Prove the two bounds and the validity of using an upper lag.
For each pulse and baseline clip the δ interval [l,u] to
±ceil(|g|) in mm. Bound R below by the largest
(floor(|g|)−u)/2 over baselines. Abstain on that pivot if
either lower bound is nonpositive. Otherwise cover q from zero
to the reciprocal lower bound in 32 equal closed bins. For a
bin [a,b] enclose the projection by

    [−u + a max(0, |g|²−max(l²,u²))/2,
     −l + b (|g|²−min_{v in [l,u]} v²)/2].

Use exact arithmetic or outward rounding. Form all nonzero
combinations of the baselines with coefficients −1,0,1. Add
projection intervals respecting signs. Intersect with ±ceil(length)
for each combined vector. Reject a bin on an empty intersection.
No direction information is assumed beyond these inequalities.
An input that already contradicts single-pulse bounds is marked
inconsistent separately. For each pair of surviving bins, use
any positive separation of two projection intervals divided by
the combined baseline length as a lower bound on |n_Y−n_X|.
Compare its square to the smaller of 2 Δ times the upper q_Y
and the largest right side of the squared form over the four
corners. Reject on strict excess, including a negative upper bound.
Eliminate a direction if any pivot eliminates all bin pairs.
Report both polarities and distinguish the order-only rejection.

For the primary gate use the same direct position search as
T-4006 `rays.two_locations` at the two rows' separate sampled
positions and the table reference. Search corrections from
0, ±450 and ±900 µs per station and solve the four squared-range
equations. Require positive depths in the original proposal range
1–2000 m and both horizontal components within 25 km of the array
centre. Check proposals rounded to mm and µs against the unadjusted
marks by exact squared ranges with 1 ms error at fixed c, no clock
shift, and separation strictly above 10 m/s times absolute emission
time difference. Keep the first accepted pair by that code. This
search can establish feasibility, never impossibility. Verify any
exclusion independently by outward interval or rational arithmetic.
Check that no accepted direct example satisfying the causal time
inequality is rejected in its valid direction. A discrepancy stops
the claim.

## Checks and reporting

* Recompute both directions at 1450 and 1500 m/s individually,
  then for the entire [1450,1500] range by interval products on
  signed differences and using the higher speed for uncertainty.
  Also repeat at the standard speed with 5 m and 3 ms instead
  of 2 m and 1 ms. These are sensitivity scenarios, not measured
  sound profiles. Keep the primary direct-fit set fixed as a
  reference. A fit at the standard speed need not fit another.
* At standard speed also allow either direct or surface-reflected
  picks independently on every row and receiver. In the direct
  nominal arrival interval lower the lower endpoint by twice
  that buoy's nominal depth, from the triangle inequality for
  its mirror across a flat surface. No bottom or refracted path.
  This deliberately conservative relaxation permits echoes
  independent of the source position. Keep the attribution to the
  same two emissions. Missing pulses or mismatched rows can
  invalidate even that assumption.
* Report the common-order result after omitting each single
  receiver, recalculating the directional constraints and keeping
  the original direct-fit set. Count exclusions surviving every
  omission. Also compare using only the individual baseline
  directions, without their combinations. Report date and
  segment/track-pair concentration, ranges after dropping each
  date, and a disjoint-row count by sorting pairs by table then
  source lines, retaining the first use of any row. Report whether
  X and Y share a track label. Track labels are descriptive only.
* Check artificial common-order examples, opposite arrival
  orders and emitted replies exactly on and inside the possible
  boundary. Include a same-source case and arbitrary surface
  choices under the reflection scenario. Prioritize a verified
  counterexample over a higher rejection count.
* The table's 25 ms reference picker floor and 40 ms pair ceiling
  select a special sample. No new audio, trained reaction delay,
  receiver identification, animal contact or playback. Consistent
  timings do not demonstrate communication. Report failures.
