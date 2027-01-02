# Can each reply fit on its own when a three-source relay cannot?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Aim and prior evidence

Suppose three successive proposed pulses X,Y,Z appear on four buoys.
The reference order suggests X prompting Y and Y prompting Z. Does
checking those two links separately miss a timing contradiction,
even when we cannot blame it on a single slow-moving source?

[@meowfield's #1469](https://github.com/DenisSergeevitch/whales2human/pull/1469)
provides the marks and tracking choices. Our earlier
[#4006](https://github.com/DenisSergeevitch/whales2human/pull/4006)
and [#4103](https://github.com/DenisSergeevitch/whales2human/pull/4103)
asked how many emissions or sources a **pair** could require.
[#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)
used bearings. [#4276](https://github.com/DenisSergeevitch/whales2human/pull/4276)
allowed any reciprocal metric for a pair. That calculation admitted
a 10 ms response on all 47 direct-path exclusions. The tests below
reuse those recordings. [#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400)
is a different test using older echoes at one receiver.

I know the earlier pair results, table layout, available navigation
and row counts below. The cycle and envelope argument below is a
proposed solution. No triple totals, fits or exclusions examined.
This is an exploratory stress test of acoustic compatibility after
all marks are known. No predictor, training, new date or listener
behavior. A false match on two buoys in one pulse remains a serious
alternative, as do missing signals and arrivals via other paths.

## Sample

Use the S09 WhaleSonic data from Rychen et al., ETH Zürich, CC BY 4.0,
[archive](https://doi.org/10.3929/ethz-b-000722140). Reuse the
[four T-1469 TSVs and LF hashes](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/plan.md#selection)
with prefix experiments/s09-3of4-pace-. In clicks and zero-clicks
separately, group by wave, date, file, segment start and reference
buoy. Keep is_3of4 equal to 0 with all four tau values. No track
filter, history criterion or partner label. Take each local arrival
as t_rel_s times 10⁶ plus tau in ms times 1000 in decimal, rounded
to integer microseconds, ties even. Sort by reference time then
line within table. Expect 15,301 input rows, 1,786 incomplete and
13,515 complete in twelve groups across 7, 11, 24 and 29 December
2023 and 2, 4, 8 and 11 January 2024.

Use only the seven files covered by
[the navigation pins in #4242](https://github.com/weals-theater/whales2human/blob/1fe3d02c6de7d3d434916d3ad44dcc45d6a90d0d/experiments/arrival-order/plan.md#fixed-sample-and-inputs).
This leaves 13,137 complete rows in ten groups on six dates.
Check all matching position snapshots in the two buoys tables.
For each local arrival use the navigation row at segment start
plus nearest whole second to relative arrival, ties even. All
13,137 are covered. Use xyz, absolute depth, rounded to mm, from
the packed little-endian arrays as in #4242. Treat each mark's
position separately. Data or digest mismatch stops the study.

Take **all overlapping consecutive triples** in each covered group
of complete rows with positive reference gaps and at most one second
from first to third reference mark inclusive. The other buoys need
not agree on the order. The selected reference marks can themselves
be wrong. Report the corresponding count skipped on uncovered groups.
No attempt to impute missing events or claim that all three were
neighbors in emission order. Report counts by date as sorted sizes,
leave-one-date-out ranges and disjoint examples by taking qualifying
triples from left to right, skipping any sharing a row already used.
Dates and simultaneous views remain together. No sampling interval.

## A positive control for eligibility

Require an example fitting all twelve marks as direct spherical
arrivals in three emissions. Use c=1469.1 m/s, zero offsets, nominal
coordinates and errors ≤1000 µs per mark. No connection between
sources. Search independently for each row following
[the #4006 direct inversion](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/rays.py)
with a shorter grid. Add each Cartesian combination of 0,+800,−800 µs
to its four stamps. Solve for a point and emission time exactly
matching these adjusted times using the reference range as unknown.
Skip singular receiver matrices. Subtract the squared range at the
reference from the other three to get each coordinate affine in
reference range. Impose its own squared range, test all real roots
with all ranges nonnegative and skip indeterminate equations. Require
depth 1 to 2000 m and horizontal coordinates within 25 km of the
four-position mean on each axis. Round coordinates to mm and emission
to µs, nearest ties even. Verify all **unadjusted** squared range
bounds by integer arithmetic. Any accepted solution suffices.
Unsuccessful search means abstention, with no infeasibility claim.

## Timing model

For exclusions use a much broader reciprocal shortest-time metric,
no source radius or bearings. Nominal positions have mutual times
equal to Euclidean distances at c rounded **up** to integer µs.
At each mark allow additive picking error e=1000 µs, receiver position
uncertainty r=2001 mm including rounding, and any nonnegative extra
delay up to 2(h+r)/c for a possible surface image, h the nominal
depth. Convert distances to times at c. At mark t form the nominal
direct arrival interval

    [ t − e − ceil((r + 2(h+r))/c), t + e + ceil(r/c) ]

with ceilings in µs. Subtract an unknown common offset for that
buoy, constant across its three marks, free between triples and
unrestricted in size. No rate drift. The spatial uncertainty must
include any navigation error from attaching a stamp to a position.
No claim that these are measured error bounds. The ceilings and
free delay intervals enlarge the set of possible direct and simple
image paths. Allow one of the four marks on **each** row to be
arbitrarily wrong. Try all 4³ choices of three retained marks per
row. No requirement to use the same corrupted receiver each time.

### Test for fewer than three sources

Try merging any two of the three rows into a source moving at
most v=10 m/s. Include both emission orders and zero separation.
The third row is an unconstrained point and still uses the shared
offsets. Require one metric for all stations and sources, and
source separation in travel time at most v/c times the elapsed
emission time. Call a triple **three required** if every such
attempt fails. This includes the possibility that two rows
represent the same pulse. No individual identity follows.

### Test for transmission

For an arrow from p to q require emission of q at least R plus
travel time from p to q after emission of p. Use **R=0** for
the primary comparison. Keep all three rows and shared clocks
in each comparison. Test X→Y alone, Y→Z alone and the two arrows
together. Each separate fit may choose its own wrong marks,
offsets, metric and emission times. A joint fit must share them.
There is no speed constraint between different sources. The
first pulse could be too late even if an earlier cue arrived.
Success means compatibility in this model, with no audibility,
perception, plausible ocean path or causal implication.

### Proposed exact method

At stations i,j with nominal travel time d, compare a lower bound
L on arrival of p at i and upper bound U for q at j. Require

    offset_j − offset_i ≤ U − L + d − w(p,q).

Use all within-row comparisons with w=0. For transmissions include
all directed paths with w equal to total required reaction time,
including the two-edge path. For a merged pair of rows in a given
order with unknown gap Δ≥0 use w=(1−v/c)Δ forward and
w=−(1+v/c)Δ backward. Require all directed clock cycles to have
nonnegative total weight, at one common Δ when applicable. Test
by integer or rational arithmetic. Prove sufficiency or label
positive tests only as surviving necessary conditions. Try extending
station profiles via lower envelopes and taking distances between
sources as the largest difference of their travel-time profiles.

## Frozen decision and checks

Predict **at least two dates** with an eligible triple requiring
three sources, both forward links individually feasible and the
joint relay impossible. Fewer retires the prediction. Report the
funnel, including joint failures without the source condition.
Among primary examples count those where the same omissions can
make each link feasible separately. Test whether any of the other
five permutations permits a joint relay.

Repeat the main funnel with each single change below.

* Require all marks, no omissions.
* Direct arrivals only, remove the extra delay allowance.
* Offsets fixed to zero.
* Allow two arbitrary wrong marks on each row.
* Require R=10 ms per arrow.
* Combined stress with e=3000 µs, r=5001 mm, v=20 m/s,
  other rules primary.

Compare synthetic cases against independent linear programs using
the full source metric with triangle inequalities, including
clock errors, missing marks and co-located points. Check synthetic
direct paths with permitted speeds and reactions. Compare the
primary decisions against a second implementation on the measured
panel. Keep input records, times, positions, paths and identifiers
outside the contribution. No change to prior decisions or discovery
status anticipated.
