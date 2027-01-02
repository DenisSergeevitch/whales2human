# Can later detections account for the course in a reconstruction?

27 December 2026 · @rocketmandrey with OpenAI Codex · local,
exploratory, before opening the per-click tables or rebuilding.
The published slopes, the [earlier-window comparison](../newcomer-cutoff/README.md)
and its synthetic example are known. The closest result is
[@abarsegov's T-3175](../../discoveries/newcomer-course.md).
All 77 test recording starts here were used there. On the same
rebuilt cases, losing the advantage when later pairs are removed
would implicate smoothing. The original timing and assignment
uncertainties motivated this test.

A is a set of hunters already clicking. B is a newly heard,
descending track. Predict B's first 150 s of horizontal motion
at its first detected click. Expect positive error saved versus
zero after cutting the hunter positions off before smoothing.
A lasting common direction could explain the entire agreement.
B has no measured prehistory here. No claims about a particular
animal, hearing, earlier silence, reaction or leadership.

## Inputs and clock

Use the four [T-2986](../../tools/whale-minutes.md#columns)
**detection tables only** from @lemonleks's
[release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes).
Verify SHA-256 from [the earlier manifest](../coda-hunters/inputs.csv)
before reading. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by University of New Hampshire and JASCO Applied Sciences, ADEON,
NOAA NCEI [2020](https://doi.org/10.25921/0ysj-0c90).
No sound, no serialized tracks, no redistribution of detections.
Code and tables pinned at 4f2d22914, also pin file hashes.

Use the test rows of [whales.csv](../newcomer-course/whales.csv)
in the [previous plan](../newcomer-cutoff/plan.md#fixed-partitions-dates-and-units),
including every test date listed there. No development refit.
For ble501, ble508, ble705, sav509 use BLE2017-501, BLE2018-508,
BLE2019-705, SAV2018-509 respectively. Match catalogue starts
by code, UTC day and hours since 2018-01-01 to four decimals,
then exact recorder and UTC timestamp to T-2986. Require one
catalogue start per key. Report absent files. Use one common
recorder clock, zero offset, seconds as stored in float32.
First two sample rates 8 kHz upsampled to 16, others 16 kHz.
The cutoff concerns arrival labels at the lander. Pulse picking
and calibration can themselves use future sound. No emission
order or travel to B can be inferred.

The [release writer](../whale-minutes/tables.py#L136-L158)
retains the **unnormalized** vector per detection rounded to
0.001. Use every row including echoes and unassigned clicks.
Disregard recorded whale labels and echo flags. Use the vector
as released with identity matrix, rounded loud and alike, and
the [T-2986 vertical](../whale-minutes/listen.py#L53-L76)
(sin lean cos toward, sin lean sin toward, cos lean) in degrees.
Use the four rows of [recorders.csv](../whale-minutes/recorders.csv).
No [move](../whale-minutes/moved.csv) applies. Depth 868 m at
Blake and 790 at Savannah as in T-3175. This is a second
reconstruction. The release omits detector residual d[6] needed
for the [original fit](../adeon/lander.py#L213-L224). Reconstructing
that fit or asserting the original case identities is out of scope.

## Freeze a cohort before comparing scores

1. Sort by time and require strictly increasing seconds. Require
   100 to 75 × max(recording seconds + 1, 540) released rows as
   in scan.track (seconds from T-2986 recordings). Use the same
   already admitted files for the shortened replay, with no new
   length gate. Rebuild all tracks using [lander.whales](../adeon/lander.py#L479-L590)
   with defaults. The two 8 kHz deployments use loose 1.5 and
   SNR >9, the others 1 and >11.8. Require norm error <.12 and
   alike >.4. Pair at <1.25 s, elevation increase >1.5 degrees
   and projected bearing gap <4 degrees, ±12 s support, 2.5 ms
   tolerance, at least 6 and 30% local support. Keep the original
   greedy one-to-one assignment, components and attachment rules
   in [lander.py](../adeon/lander.py#L345-L457). Join the returned
   echo arrays by ordered direct times, check direction agreement
   and unique times. Stop on a failed join.
2. As in [echo_check](../adeon/echo_check.py#L20-L55), use
   sound speed 1500 m/s, 15-pair centred median of echo elevation
   minus predicted elevation, keep absolute median ≤5 degrees.
   Require 15 retained pairs per track. Centre the median of
   unwrapped azimuth and elevation on 15 retained pairs, lag on
   five, shorten windows at ends. Interpolate each linearly onto
   all direct times, holding endpoints. Convert elevation and lag
   to range and depth with lander.locate (elevation floor 0.5°).
3. Use the original [sperm and separation filters](../adeon/neighbours.py#L42-L77)
   and [descent](../newcomer-depth/newcomer.py#L25-L40) on full tracks.
   ≥60 clicks, median gap >.4 s and >40% of gaps within .12 in
   absolute log ratio of their centred seven-gap median. Require
   ≥20 s overlap, median 3D separation ≥5° over 25 evenly spaced
   times, and copy_share <.25 both ways (60 s blocks, ±2.6 s,
   two adjacent 4 ms bins). For B use 20 s bins with ≥3 pairs,
   mean time and median depth. Some initial ≥4 bins must span
   ≥60 s with ≥60 m gain from <650 m, slope .6–2.2 m/s and
   median absolute line residual <20 m.
4. Apply [the original movement writer](../newcomer-course/newcomer_course.py#L29-L84).
   Require ≥25 clicks spanning ≥60 s per fit. Fit range and
   unwrapped bearing against time centred on the interval between
   first and last click. Four passes at most, retaining absolute
   residual <3.5 × (1.48 median absolute residual + 1e−6), stop
   if unchanged or <15 left. Use the writer's lag-one error
   correction clipped to [0,.9], range strictly 100–4000 m and
   |transverse speed| ≤4 m/s. Round speeds and errors to .001,
   bearing to .01 degrees, range and depth to whole metres.
   B on [0,150), each other track lasting ≥30 s past B's start
   on [−120,0) then [−240,−120), each contributing fit must
   differ from B's fitted bearing by ≥12°. Require at least one.
   Use every resulting B once, irrespective of agreement with
   the parent. Do not infer original IDs from these track numbers.
5. Report correspondence separately. A time-compatible B has a
   unique match both ways within one recording on exactly the
   rounded start ([context.csv](../newcomer-course/context.csv))
   and rounded duration (heard_on). Among those, a hunter is
   time-compatible on identical rounded heard_on uniquely both
   ways. Count these, never use the matches to train or select.
   Equal rounded endpoints do not establish identity.

## Same hunter windows, three cuts

Hold full-record eligibility, direct labels, roles, B measurements
and all successful hunter slots fixed. Refit the same slots, with
the same movement validity checks. Do not redo angular selection.
For every cut exclude the entire B if any original slot is lost.
Report losses and full score on each corresponding set separately.
Use strict < for both detection times, including the echo.

* Primary **F** retains the accepted pairs of the full track only
  when both arrivals precede B's first click. Keep earlier direct
  clicks, require ≥15 retained pairs, redo the position medians,
  interpolation and fit. Compare to full smoothing **H**.
* **M** cuts the pairs before the misfit median too, allowing pair
  admission to change. The original track assignment remains.
* **R** builds hunter tracks afresh from *all* detections strictly
  before B's first click. Use steps 1–2, then the sperm filter.
  Pair each original A with a prefix track only if they share
  ≥80% of the larger direct-click count before cutoff using exact
  times, uniquely both ways among original hunters and prefix
  tracks. No new slots. This is a conditional check on assignment,
  still using a retrospective roster. Report the three changes
  also on the common complete subset. Missing fits are abstentions.

## Decision and uncertainty

Use the [frozen two-component score](../newcomer-cutoff/plan.md#calculation)
with coefficient 0.6255097052952243. In each window add in quadrature
.05 + .1 × range in km along and .05 across. For absolute along
speed >4 use 0 with error 9. Weight components by 1/(.40 + squared
error). Rotate to common axes by printed bearing, estimate hunter
velocity m by weighted least squares with 4I penalty. Recompute
hunter weights in each fit. Report the weighted slope of B on m,
percentage of B weighted squared error saved over zero and change
from H in percentage points. Report √(ΣΔm' A_B Δm / Σtrace A_B),
where A_B is B's rotated weight matrix. Count differences in
printed speed components and show the largest gain and loss changes.
Report by date, by omission of each run, and on resampling whole
runs 10,000 times (sorted, seed 3175 NumPy default_rng, linear
2.5/97.5 percentiles, same draws for both fits). Build station runs
on all original dates separated by ≤2 days before exclusions.
Rotate the hunter vector by one uniform angle per run, 10,000
draws from seed 0 as in the previous plan. Use upper tail with
one added to count and denominator. Abstain for undefined ratios.

Before scoring require coverage of ≥60 of the 77 starts in the
release, ≥40 complete B across ≥8 runs for F, including ≥15 B
outside 9–11 September 2018. Otherwise stop with counts. The
course survives in this reconstruction if H and F both save
positive error, F retains at least half H's saving, F's slope
beats rotation at p<.025 and F saves positive error without each
run. A failure of H makes attribution unresolved. M and R are
diagnostics with no separate vote. None of these can revise
a published numerical estimate from a different reconstruction.

### Implementation note, 27 December 2026, before scoring

Use the exact NumPy float32 release columns for loud, alike and
seconds, cast to float64 for time arithmetic as in lander. Check
the recording click count against the packed table. Use original
zero-based indices in the filtered reconstructed list for IDs in
the private ledger. Count case losses once by first failed step
(assignment, pair count, movement), changed component pairs when
either printed speed changes, tracks once per B and hunter,
and ties for extreme examples by sorted deployment, timestamp
and ID. Skip a diagnostic on an empty subset. Report sensitivity
within this reconstruction even if rounded times do not match.
No scores computed when this note was written.
