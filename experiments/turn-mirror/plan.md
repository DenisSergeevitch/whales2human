# Can both sides of a turn forecast be known at issue?

T-1474 · @ormeilu with Codex · 27 December 2026 · exploratory plan before calculation

Closest are [#1474](../../theories/current/signed-bearing-overlap.md) and
[#2480](../../theories/failed/contact-direction.md) on this same sw061b
recording, Dominica 2 March 2015. A side that survives truncating BOTH
trains and calibrating only on past motion and pulses, and beats continuing
the existing turn as well as a mirror image, would distinguish orientation
from persistence. The original 31 overlaps, calibration, named misses and
eight #2480 cases are known. [#2946](../../theories/failed/wearer-rotation-match.md)
and [#3129](https://github.com/DenisSergeevitch/whales2human/pull/3129)
check focal labels or delay, not this prediction. See the [movement guide](../../theories/current/listener-summary.md).

## One spent encounter

Use [these inputs and hashes](../README.md#signed-bearing-overlap-turns)
at b995a4e191. [S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag
et al. aab40e2, lines 2–219 only, [S07](../../SOURCES.md#s07-wham-clips)
Paradise et al. a2e5d6d, WAV 1204–1422 except unmatched 1390 (hash it too),
[S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 sw15_061bprh10.mat.
DSWP fieldwork. Keep both channels, S01, all dates spelled differently and
other tags of this day together. No other day, reservation or independent
test. No sw061b dispute in tools/coda-pairs.csv. No qualifying new paired
track found in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All ten REC blocks, even when shallow or closely spaced. Never infer silence.
Focal 0 is putative A, 1 putative wearer B. No identity by role number.
Assume the retrospective labels and crop join given. Neither direct paths,
audibility nor live label availability is guaranteed.

## Audit two conditions of the original forecast

1. Reproduce the exact [parent](../signed_bearing_overlap.py) Panel 1 union.
Order by first REC occurrence, numeric Whale then line and zip to increasing
WAV. TsTo = first arrival mark on B in seconds, corresponding to 0.5 s
of crop. Add successive ICIs up to nClicks, stop at a nonpositive or
missing gap. For every B take first A 0.01–1 s later (earlier line on
ties), keeping first B in file per A. Also take earliest B that far after
each A. Require some such partner with median lag >4 µs apart in absolute
difference. Parent uses all B, A through t=TsTo(A)+1 s. Ignore marks within
3 ms of another train in REC (through t for A). Round to nearest sample
(ties even), 120 kHz stereo int16. Take 512 samples starting 256 before,
reject absolute integer ≥32760 over [-240,240), keep 2–45 kHz DFT bins.
Use greatest summed absolute amplitude at indices 64–447, first tie.
Hann 128 samples starting 64 before peak, pad to 256, correlate channel
2 against 1 with 16× Fourier interpolation, maximum signed normalized
correlation ≥.7 over ±round(40 µs × 1.92 MHz), earliest tie. Positive
lag means channel 2 later. Require three accepted clicks per median.
Published heading trailing ten samples through floor(10s) at A−5, A, t
and t+5, resultant ≥.90 each, finite pressure at t, absolute pitch <60°
at A and t. Map tag y into body coordinates via the two orthonormal
frames from normalized A, horizontal M and their cross product in raw
and published whale coordinates at floor(10 TsTo). Let x be its forward
component. Fit intercept a and slope b by OLS of full focal REC median
lag on median x in blocks with ≥5 measured wearers. Require |lagA−a| >
|bx|. Count how many of this union still separate at t using identical
partners, **both** collision lists cut at t and **both** analysis windows
ending by t (floor available crop frames, exclusive). Report failures
by line and how many also exceed |lagA−a| > |b|+1.5 µs in the original
panel. One failure suffices against universal availability. Keep this
retrospective audit apart from the following predictions.
2. Repeat the calibration design rank check with the fixed forward axis
of [#2647](../../discoveries/drifting-posture.md) from [stays.csv](../nose-axis/stays.csv)
instead of interpolated posture. Restrict to starts in [0,7323) s, the
first stay. Recompute qualifying full focal medians there. Report lag
span and whether an intercept and slope can still be estimated. The
stay uses future data and must never feed forecasts.

## Forecast under opposite installations

Use only raw A,M,p. Following [the pressure method](../nose-axis/plan.md),
fix one swimming axis n in tag coordinates from [500,3300) s inside
the first deep dive. Average 50-sample blocks from 500, normalize
acceleration means. Omit first and last blocks. Fit minus next minus
previous mean depth divided by 10 s (ascent positive) on gravity and
a constant by least squares. Start with all blocks. Refit at most 20
fits total, keeping absolute residual ≤3 max(0.05,1.4826 median absolute
residual of current inliers), stop on unchanged set. Normalize the three
slopes. Require finite inputs and all-block R² ≥.8. No initial pressure
fault, post-release interval or published roll. Assume no slip over this
short record, test heading with uncorrected tag x separately.

Use the [#2480 reader](../contact-direction/signal_side.py) for both
roles with identical join and mark rules, requiring crop length within
2.00001 samples of Duration+1 s. Issue j=floor(10 TsTo)+10 ticks on a
10 Hz clock starting at zero. Use all 218 rows for collision and echo
through j/10. Reject a matching ordered triple with distinct indices,
absolute time offsets ≤50 ms spanning ≤1.5 ms. Remove marks within 3 ms
of another row or <10 ms from issue. Read floor((.5+j/10−TsTo) × 120000)
frames at most. Butterworth order 4 bandpass 2–45 kHz forward/backward
on that prefix only. Require ±300 samples around rounded mark, peak
summed absolute channels within ±240 inclusive. Use ±60 inclusive around
peak, reject raw absolute ≥.999 full scale or filtered peak below 10×
median absolute prefix in either channel. Hann, pad to 256, Fourier
resample 32×, normalized signed circular correlation on ±5 samples,
first maximum, reject boundary or below .70. Require ≥3 lags, MAD ≤2 µs.
[#3710](https://github.com/DenisSergeevitch/whales2human/pull/3710)
tests independent shifts for replicas. Such shifts could absorb the
interchannel delay here, so use one common peak. Masking and competing
paths remain possible. Exclude known incomplete lines 52,129 as targets.

For each other start after 3310 s and before 26730 s with a delay d,
take median m of the latest five measurable focal prefixes whose own
issues strictly precede A (sort by issue then line). No earlier block
from the future, no fitted channel order. Given one fixed n the wearer
projection is n_y. For each assumed signed baseline b = +20 or −20 µs
(3 cm at 1500 m/s, scenarios only), fit offset m−b n_y. Both fits have
identical wearer residuals. Use q=d−m+b n_y and
k = y component of unit(gravity × n) at the tick just before onset
(i=floor(10 TsTo)−1). As in #2480 require |d−m|>4, |q|≤|b|+1.5,
|q|>|b| sqrt(1−k²)+1.5, k nonzero. Sign is sign(q k/b). Report each
installation, their intersection and opposite signs. Also check ±17
and ±25 µs separately. No absolute side claim from assumed geometry.

Heading at a tick is atan2(n·east,n·north), north = unit(M orthogonal
to A), east = unit(A) × north. Average circularly over the last five
ticks including that tick. Require finite directions and resultant ≥.90
at each endpoint and absolute axis inclination <60° at i,j. Turn is
later minus earlier wrapped to [−180,180), right positive. Already turning
means ≥1° absolute change i−10 to i. This is a trailing detection,
never backdate it. Following [#3706](https://github.com/DenisSergeevitch/whales2human/pull/3706),
check first threshold crossing on ideal flat headings then ramps ±2, ±5,
±10°/s starting at each integer tick −20 to +20 around cue zero, zero
displacement at start, scan −30 to +40 with full history. Include flat.
Report early flags and delays.

Predict sign j to j+50 by side versus its angular mirror (negative),
prior one-second sign and most recent one-second sign at j. Score correct
counts (zero prediction or outcome half), also prior agreement at i.
Compare on identical events, no thinning. Require both sides, a strict
win over each alternative and after each REC deletion, and persistence
at j+100 (turn from j) before considering any candidate. Report missing
follow-up separately. Repeat +20 shifting motion ticks by ±5 (clock
stress, no estimated offset or drift), and replacing n by tag x for
motion only. No path delay added to received times. No position or
verified course. Shared dive, head or tag motion may drive signs.

## What could this study detect?

Even perfect sign recovery on one day gives minimum one-sided sign
probability 1/2, deleting it leaves none. No sensitivity claim about
a biological response. This tests deterministic availability and
identifiability and measures conditional forecast errors. Run
`python3 -IB experiments/turn-mirror/run.py "$D"` with NumPy and SciPy,
check key counts with separate arithmetic, keep all misses and abstentions.
