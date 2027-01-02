# Could one have known that pitch before the first click?

27 December 2026. Performed by: @weals-theater (with OpenAI Codex)

Before scoring. I know the [drift result](../../discoveries/drifting-posture.md),
the code of #2647, #2669, #3486, #3595 and the reported failures of
[#3797](https://github.com/DenisSergeevitch/whales2human/pull/3797).
On those same Dominica dates, #3797 checks that later **pitch** samples
do not enter a forecast and explicitly notes retrospective calibration.
If later **instrument** samples alone can change the estimated past,
that check cannot establish availability from the sensor prefix.
#2647 even tests withholding the scored dive, but its remaining dives
can include later ones. What coverage and angular stability could one
get instead using only earlier completed dives?

This is a measurement audit. No new encounter, playback, listener,
biological replication, forecast contest, or change to progress.
A real forecasting advantage from the dependence would need a separate
test. The recorded traces and timing labels themselves are processed.

## Fixed input and denominator

Use the [digests](../inputs.sha256) of Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2, the 14 files in [inputs.tsv](../coda-in-progress/inputs.tsv)
plus sw14_119b and sw15_090b, the available second views on those dates.
Leave out 115b (known bad posture) throughout. Use Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, digest in
[heard-call.sha256](../heard-call.sha256). Keep source files external.
Read [known faults](../../tools/known-faults.md). Use the supplied
sampling rate and file clock, sample zero at time zero.

Rebuild the primary #3797 panel exactly on its original 13 usable files,
including its retrospective coverage masks. Follow its
[plan](https://github.com/weals-theater/whales2human/blob/4143075f3d381d3919a365f693b6bf391c3bb246/experiments/pitch-clock/plan.md)
through construction of the harmonic predictor P. Focal 0.0, first click
t, third t+d. Mean of the 120 past pitch values and P are inputs.
Y is pitch at t+d+4 minus pitch at t+d+2. No ridge fit or refitting
on a selected subset. Report all counts by tag. Roles, boundaries,
attachment, repairs, valid future outcome and marked starts define a
retrospective evaluation set only.

## Paired future intervention

Test calls whose full window including interpolation brackets lies
in one active #2647 posture repair. Exclude the mirrored files for this
test to isolate that repair. Cut at the first complete five-second block
boundary strictly after the final bracketing sample of Y (blocks from
sample zero, size round(5 fs)). Require this boundary at or before the
start of the first candidate deep dive on the tag (#2647 axis.parts).
Count exclusions. This fixes all observed motion through the outcome,
including the end of a partial block, before changing any input.

Rotate only the suffix of tag-frame acceleration and magnetic field
by each of ±20° about each of the three tag axes, as a simulated
change of mounting. Repeat at ±5° and zero. Pressure and the observed
prefix stay fixed. Recompute the #2647 repair conditional on its original
application mask and metadata. This tests the estimator, not whether
such a change happened or would be flagged by a full diagnostic.
All dive axes rotate together, which preserves fit and grouping,
so one may rotate their sum and rotate just the suffix of calm gravity
blocks before taking the component medians anew. Check the zero version
against the stored turns (require past mean, P and Y within 0.01°,
investigate any exception, do not silently drop it). Also recalculate
from changed sensor samples for the first eligible event of each tag.

Measure per call maximum absolute change in mean, P and Y over the six
directions for each size. A mean difference >0.01° at 20° is a witness
against prefix invariance. Call the sensitivity large across dates
only for a mean change >5° on at least two dates. Count |change| >1°
for P and Y and opposite signs for each where both magnitudes exceed
1°. Report maxima and medians, also by rotation direction. Margins
are engineering choices. These are stress tests, not frequency estimates
of undetected slides or independent draws. With no cases, no verdict.

## Prefix alternative

Take only tag-frame A, pressure p and fs. Do not import deployment limits,
tag identity corrections, prior posture, published dive validity, future
calm blocks, whole-file filtering or fault interpolation. Use raw pressure
runs >10 m closed by an observed sample at or below 10 m, lasting >300 s,
maximum >200 m. Discard runs touching nonfinite pressure or values
outside [−5,2000] m (include the two boundary samples). Require both
boundary samples. Use nonoverlapping blocks as above. Require complete
left and right neighbour blocks even for the central pressure derivative.
Use only triples with pressure finite in that range and central mean
acceleration finite and nonzero. Use central blocks wholly within the
run. Release a dive only after its closing sample and the right neighbour
of its final whole block have been seen. Never use a file end as closure.

Use the robust linear slope of ascent speed on normalized block mean
acceleration with intercept, as in [axis.py](../nose-axis/axis.py).
Require at least 100 usable blocks, R² ≥0.8 and angle between estimates
on alternating 120 s sections ≤10° as in #2647 (undefined fails).
Use the normalized sum of readable directions since the last reset.
Reset to the newly released direction if it differs from the running
direction by ≥10°. Never revise past estimates. Compare also just the
latest released direction. At the start of every readable dive score
both against the direction estimated from that dive, regardless of
whether it starts a new stay. Count missing prefixes, angular median,
90th percentile and ≥15° misses per tag, pooled and omitting each date.
Only for scoring restrict to dives inside #1632 on/off limits. These
targets are another pressure fit, not anatomical ground truth.

At every #3797 t, use exactly the samples strictly before t. Count
absent directions and then absent up vectors. For up take the component
median of normalized calm gravity from usable triples since 180 s before
the first dive start of the current prefix group, depth <3 m and absolute
ascent speed <0.15 m/s, at least 12 blocks. Project perpendicular to the
direction. For comparison only use the 5.6° inclination convention of
#2647 to obtain pitch (a fixed, retrospectively learned constant).
Hold this frame fixed for the entire window and report changes in mean,
P and Y versus #3797 as above by active repair and elsewhere. Show also
zero inclination (no learned angle). These pitch comparisons mix protocol
differences. Only the paired intervention isolates the suffix. Check
prefix estimates by actual truncation at the first and last event on
each tag and synthetic unfinished dives. Distinguish missing calibration
from measured disagreement. Report coverage without any minimum sample
claim. No exchangeability or p values assumed.
