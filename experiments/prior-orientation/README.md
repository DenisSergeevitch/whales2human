# Replaying the orientation audit

[Result](../../theories/current/prior-orientation.md) ·
[Plan](plan.md) · [Additional exploratory test](posthoc.md) ·
[Full output](results.txt)

Use Python, NumPy and SciPy (checked on 3.12.16, 2.3.5 and 1.17.0).
Place external files under D outside the checkout.

- D/s.csv is the [S19A table](../../SOURCES.md#s19a-retagged-deployment)
  of Assayag, Gero, Paradise and Diamant at aab40e2. Collection by
  the Dominica Sperm Whale Project. Data terms unclear. Link only.
- D/S06 contains the 13 S06 files other than 115b in
  [inputs.tsv](../coda-in-progress/inputs.tsv), plus
  `sw14_119bprh10.mat` and `sw15_090bprh10.mat`
  ([file IDs](../frame-qc/files.tsv)). Jacobs et al.,
  [S06 v2, CC BY 4.0](../../SOURCES.md#s06-depth-and-posture).
  We derive directions, simulated rotations and angle summaries.
  No source rows or raw samples are included.

Run from the repository root. Use the revision of this PR if
[dependencies](dependencies.sha256) have changed since.

```sh
python3 -I experiments/prior-orientation/test_prior.py
OPENBLAS_NUM_THREADS=1 python3 -I experiments/prior-orientation/audit.py D
```

Input digests checked against [inputs.sha256](../inputs.sha256) and
[heard-call.sha256](../heard-call.sha256). Expect 93 readable dives
in bounds, 1,789 windows, 52 paired interventions, 485 missing prior
directions. In the output, dive rows show total, available, then median,
90th percentile and count ≥15° for prefix mean and latest direction.
Triple columns show past mean, P and Y. `large` counts absolute changes
above 5°, 1° and 1°. `witness` counts past mean differences above 0.01°.
Only `suffix` tests the paired witness. The last block is post hoc.

## Rules inherited by the plan

This spells out the references used in the original plan. The
[#3797 protocol](https://github.com/weals-theater/whales2human/blob/4143075f3d381d3919a365f693b6bf391c3bb246/experiments/pitch-clock/plan.md)
and [implementation](https://github.com/weals-theater/whales2human/blob/4143075f3d381d3919a365f693b6bf391c3bb246/experiments/pitch-clock/score.py)
determine the evaluation panel. Use one view per date as listed
above (omit the two extra views). Focal 0.0, at least three clicks,
finite first two gaps each in [0.015,1] s. Keep every mark, by TsTo
then source order, without checking other calls. Use t = TsTo,
d = sum of these gaps. Use [s06](../../tools/s06.md) with faults, end,
compass (acc) and posture. Window [t−12,t+d+4] must lie within both
the sampled record and the [attachment limits](../behaviour-labels/deployments.csv)
trimmed 30 s each side. Reject intersections including endpoints
with a posture jump, listed depth fault expanded by ±1 s, or the
6,432 s skip on 091a. The archive clock is used unchanged.

Interpolate pitch in degrees at t−12 through t−0.1 s by 0.1 s, and
at t+d+2 and t+d+4. Require finite values and likewise for depth at
t−0.1 and t−5.1. Interpolate linearly between floor and ceiling in
sample coordinates rounded to nine decimal places. The ceiling at
t−0.1 must precede t in decimal arithmetic. Fit the 120 past values
by ordinary least squares with intercept, linear time and sine and
cosine, time relative to t. Minimize squared error over 0.08 through
0.30 Hz by 0.01 Hz, lower frequency first on ties. P is the difference
between the fitted harmonic terms at d+4 and d+2. Y uses measured
pitch at these times. No forecast model is trained here.

The [#2647 algorithm](../nose-axis/plan.md) defines the counterfactual
repair. Depth is first mended by [#1927](../pressure-faults/faults.py).
Take >10 m runs longer than 300 s reaching >200 m, clip to attachment,
use nonoverlapping blocks of round(5 fs) samples. Regress ascent speed
(negative central difference of block depths per second) on normalized
mean acceleration and intercept. Use whole blocks with finite gravity
and published transform. Starting with all, keep residual magnitudes
at most three times the larger of 0.05 and 1.4826 times the median
absolute residual on the current set. Refit until stable or 20 fits.
Normalize the three slopes to a direction. Require 100 blocks, R² ≥0.8
on all retained input blocks before outlier cuts, and ≤10° between
directions from alternate 120 s sections timed from the first valid
block. Use the [stay rule](../nose-axis/frame.py) in chronological
order, starting a new group at ≥10° from the normalized sum so far.
The first group extends back to attachment and the last to detachment.
Within each group plus up to 180 s each side within attachment, use
at least 12 calm blocks by the criteria in [plan.md](plan.md).
Project the componentwise median gravity perpendicular to the group's
mean direction n, normalize to u, and use x = cos(5.6°) n − sin(5.6°) u
as the forward axis. Pitch is arcsin of normalized acceleration along
x. The saved mask applies where drift is flagged or rounded misalignment
is ≥20°. It is deliberately fixed during perturbation. No retraining
of metadata, redesign of the mask or perturbation of pressure.

## Reusing the prefix rule

Use [prior.py](prior.py) with tag-frame A, unpatched p and fs.
`state, up = Prior(A, p, fs).at(cut)` gives the latest released
direction, group mean and perpendicular up vector available from the
first `cut` samples. Use `state.mean` only if state exists. Abstain
from corrected pitch if either object is absent. To test a later
feature, compare the answer to evaluating on A[:cut] and p[:cut].
Use a sample count fixed by the clock, never the time of the next
successfully calibrated interval.

The prefix estimator reuses the regression constants above, but
the [separate release and validity rules](plan.md) depend only on A,
p and fs. No inherited whole-file interpolation or attitude fields.
For a dive ending at exclusive sample b and block length s, the
release count is max(b+1, (floor(b/s)+1)s). This includes the end
boundary sample and the whole right neighbour used for the last
central difference. Calm block k requires (k+2)s samples.
The routine precomputes released states, then selects the last
available one without any later revision. First and last events on
each tag are checked against actual truncation. [Synthetic tests](test_prior.py)
cover missing data, unfinished dives, pressure bounds, the right
neighbour, averaging and resets at both sampling rates.

## Independent paired reconstruction and sign check

Run with the same files from the same working directory.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/prior-orientation/rebuild.py D
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/prior-orientation/cone.py D
```

[rebuild.py](rebuild.py) takes the three witness tags, identifies
their eligible cases independently and calls the original #2647
dive and turn functions. It repeats the dive fits on rotated
acceleration samples for all rotations and rebuilds each calm-block
median. The finite-turn mask stays fixed. Magnetic beat diagnostics
do not enter the estimated forward direction. It fits each frequency
with a separate least-squares solve. This agent knew the first counts.
It neither imports the new fitter nor tests the other ten tags.

The [output](rebuild.txt) agrees on 24 + 26 + 2 cases, the maxima
and the reversal counts. In an initial zero check, treating rounded
stored turns as exactly orthogonal gave a maximum discrepancy of
0.000228°. In the final check the stored matrix transforms all three
components before normalization, as in the reader. Its discrepancy
is at most 0.000206°. Both meet the original 0.01° rule.

The [additional sign check](cone.md) has its own [post hoc plan](cone-plan.md),
[script](cone.py) and [full counts](cone.txt). It asks what remains
identifiable if a fixed orientation is known only within a given angle.
