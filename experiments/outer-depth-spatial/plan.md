# Do both outer tracks approach the middle track's starting point?

29 December 2026 · T-4513 · @SeiOkami with Codex

[#4513](https://github.com/DenisSergeevitch/whales2human/pull/4513)
used changes in depth to score one-minute movement after changes in the
middle click interval. Their signed sum cancels common vertical
displacement. It can be positive with only one inward movement. Even with
both signs inward, the outer tracks could be swimming farther from the
location of the middle track. On the same three-track episodes, compare
the stronger two-sign vertical rule with approach to one fixed point in
three dimensions. The vertical proxy predicts that when both signs are
inward, both straight-line distances to that point shrink. Horizontal
movement or vertical overshoot can make one or both distances grow.
[T-2576](../../theories/failed/depth-choice.md) and
[T-3368](../../theories/current/pace-depth-choice.md) compare ways to
choose a depth neighbour. This audit tests what the movement measure
represents. It does not fit or retest a pace coefficient.

## Inputs and reuse

Use the four Blake Escarpment deployments in [T-2986](../../tools/whale-minutes.md):
BLE2017-501, BLE2018-508, BLE2018-384 and BLE2019-705, exactly the inputs
and recordings previously used by [T-4513](../outer-depth/README.md).
Credit @lemonleks after @abarsegov for the derived tables, the University
of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI for
[SADEON](https://doi.org/10.25921/0ysj-0c90), and Bruce Martin and
Jennifer Miksis-Olds for [SADEONP](https://doi.org/10.6084/m9.figshare.16595684.v2)
(CC BY 4.0). Source terms apply. Use only aggregate summaries and
derived movement differences in the report.

Use [commit 88082edaae8bec698a3e16959898439d24224b44](https://github.com/DenisSergeevitch/whales2human/tree/88082edaae8bec698a3e16959898439d24224b44/experiments/whale-minutes)
under experiments/whale-minutes. Read days.csv (CRLF normalized to LF)
and one gzip file per deployment under each of whales, recordings and
minutes, unchanged. Verify the SHA-256 values in
[T-4513 inputs](../outer-depth/inputs.txt) pinned at upstream commit
17a427defdd6b1d084c02b253203027dbef7eb91. Rebuild the SHA-256 manifest
24c71f393fcaa7dbcb194f0b253cedf865a3e3c4a6e760820c4eb2c32dfc9d3e
as lines of digest, two spaces, relative POSIX path and LF. Order days
first, then whales, recordings and minutes, with deployments in order
of first listed day within each folder. Reject invalid hashes,
non-unique identifiers or unlinked recording, day, track or minute keys.

All exposures are exploratory. The published screens and coverage,
including 56 earlier and 38 later issues (43 and 31 with two final
depths), are known. No geometry outcomes have been computed. The whole
run of consecutive listed UTC recording-start dates across all four
deployments is the grouping unit. Include unscored dates when forming
runs. The earlier runs end before the first listed BLE2019-705 day.
The later runs start after the last listed day from the earlier three
deployments. Quarantine all intervening runs. Report the periods
separately. Shared animals may occur within or across runs. There is no
training fit and no reserved sample.

## Reconstruct the episodes

Follow the [original plan](../outer-depth/plan.md) and its
[selector](../outer-depth/episodes.py). Per recording require at least
three tracks in the file index, array fit at least 70 and day kind other
than 'other'. A track needs steady at least 60 and uneven at least 0.5
and less than 10. Exclude track interval at least 1.4 s with low at least
0.9 when both are present. Blank required values fail the relevant
screen. Allow uncertain day kind. Keep only full scheduled minutes
0 through floor(seconds / 60) minus 1.

Find the first minute m from 1 through floor(seconds / 60) minus 2
for which three eligible tracks have depth, bearing and positive
click interval at both m−1 and m. Require all three depths at m to
differ and all six pairwise circular bearing separations over the two
minutes to be at least 20 degrees. If more than one trio qualifies,
maximize the minimum of the six separations, then choose the smallest
sorted tuple of numeric track IDs. Label U, M, V by ascending depth at
m and keep those roles. The decision is the end of minute m, with M's
detected usual-click interval change measured from m−1 to m. U and V
are putative receivers only. The horizon is minute m+1. Require no later
data from M. Do not reselect on missing measurements.

Keep track IDs local to each recording and all position variables from
the same tracking run. Use the calibrated T-2986 tables, not the earlier
range-projection or wrong-vertical versions. A constant rotation or
reflection of any recording's local XY axes leaves distances unchanged,
so north alignment and cross-recorder offsets are unnecessary. The
depth and range calibration can still affect geometry. Known
BLE2018-384 lean and hourly hum can affect localization and click
detection. Report the result with BLE2018-384 omitted, and separately
with uncertain day classifications omitted. No classification as
a live signal or hearing inference uses these retrospective filters.

## Paired comparison

For geometry require finite depth in [0,1500] m, finite nonnegative
horizontal range R and finite bearing b in [−180,180] degrees for U,
M, V at m and U, V at m+1. No imputation. Reconcile issued and
two-depth counts with the published four totals before scoring. Count
loss of depth coverage and further loss of position coverage separately.
Convert to (R cos b, R sin b, depth) in metres, using radians in the
trigonometric functions. M's point at m is fixed for both endpoints
and comparisons.

For U the signed inward depth motion equals final minus current depth.
For V it equals current minus final depth. Compare the Boolean 'both
positive' to 'both approach': for each outer track subtract its final
distance to fixed M from its current distance. Treat absolute spatial
change at most 1e-9 m as a tie. Count all four cells among the complete
geometry opportunities. Count strict counterexamples separately: both
inward depth signs and at least one spatial distance grows by more than
1e-9 m. For each strict case report anonymous episode ordinal (sorted by
start UTC then deployment within period), run ordinal among all sorted
runs, U and V's signed depth movement and spatial distance change.
Decompose each growing squared distance into horizontal and vertical
final minus initial squared distances. Count counterexamples for which
both absolute depth distances to M also shrink, so crossing alone
cannot explain the discordance. Use strict inequalities for depth.
Also give the false-positive count and denominator among the complete
cases whose measured previous M interval divided by current M interval
is at least 1.20. This fixed raw pace comparison is descriptive, without
a fit or an arrival estimate.

Compare the proportion of complete vertical positives that are spatial
positives with the spatial-positive proportion across all complete
cases, an unconditioned benchmark. Report both fractions by period.
Report vertical-positive count even where only depth can be scored.
The estimand is a catalogue comparison. One strict counterexample
falsifies the proposed implication on these estimates. Zero such
counterexamples leaves it unrefuted on the measured subset, with no
test when there are no vertical positives. Report all unscored
opportunities and leave zero denominators undefined. Report the
leave-one-run-out minimum and maximum of the fraction of strict
counterexamples among complete vertical positives, skipping and
counting undefined deletions. No interval treating recordings as
independent animals.

For a scale check, assume each measured range may move by up to 5%
of itself, each bearing by 1 degree and each depth by 5 m. These
hypothetical bounds are not measured instrument errors. For one
position, the displacement is bounded by
sqrt((0.05 R + 2 R sin(0.5 degrees))² + 5²). For the change in each
distance add the bounds on the two outer positions and twice the bound
on the fixed middle point. Count strict counterexamples that remain
strict throughout these bounds: both signed depth moves exceed 10 m
and at least one estimated distance increase exceeds its summed
bound plus 1e-9 m. This uses a sufficient condition, not a sharp
error bound. Lack of a surviving case leaves sensitivity to position
error unresolved.

## Replay and interpretation

From the repository root with Python 3.11+ and the pinned Git objects
available, run python -I experiments/outer-depth-spatial/score.py and
python -I experiments/outer-depth-spatial/check.py. No network, training
or raw audio is required. Independently enumerate the trios and
recompute distance with the cosine rule. Compare per-episode decisions,
all counts and the coverage to the main Cartesian calculation. An
input mismatch or unexplained count disagreement stops interpretation.

Minute summaries of detected clicks are positions at a coarse recorder
time, not synchronized tracks of the whales' bodies. There is no
independent confirmation of the echo paths, the acoustic cue's presence
at either outer animal or the timing of its arrival relative to
motion. The three tracks may share a prey layer, even if they never
approach a common location. The audit addresses the geometric proxy
only. A response would require independent positions before and after
the cue, continuous coverage and bounded arrival times on new
encounters.
