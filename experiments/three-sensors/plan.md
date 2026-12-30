# Can three hydrophones exclude a near arrival at the other source?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Prediction before extracting these lags.** In case 9, using only
the three base hydrophones for local delays, the calculated minimum
in both directions will exceed 15 ms even with 25 ms extra path
or pick delay. Require a joint physical example and the controls
below. Any failure leaves the prediction unsupported. No other
case, choice of peak or sensitivity replaces it.

This is exploratory. In [T-4535](../two-clocks/README.md)
and [#4890](https://github.com/DenisSergeevitch/whales2human/pull/4890)
we have seen the four-sensor angles, gap tests, example fits,
layered bounds, sub-band conflict on 31 October and the three
alternative lags, all involving raised channel 1. Its neighbours
are coplanar. The plane itself tilts. Both signs of the unknown
component matter. Asked after seeing the conflict, this test
cannot confirm the chosen bearings independently.

## Cases and readings

Use [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
Blake Escarpment, UNH and JASCO via NOAA NCEI. Pin inputs at
[268f1a2](https://github.com/DenisSergeevitch/whales2human/tree/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks).
Use all five same-order measurable close cases in T-4535. Score
9 and 18 individually, give 1 and 3 (one file pair) and 24 as
comparisons on the two other dates. Also show what survives
excluding possible hum files or T-3198 overlap as flagged by
T-4535. Removing the two possible hum files of interest already
removes both main cases. No fresh dates or population test.

Use original samples of A and B at 384 and 705 from
[T-3326](../ble-missing-middle/echo-cases.txt), witness station
first in that table. Take its zero-shift rows in file order,
its two SHA-256 manifests, no held T-1545 files. Selection and
heading training already used all four channels. Locally read
only columns 2, 3 and 4 (one-based) at 16 kHz. Require four
channels in the file, and 3,200 samples before and from each
peak. Filter each such 6,400-sample cut in double precision using
fourth-order Butterworth bandpass and SciPy default sosfiltfilt.
Use symmetric Hann windows.

1. As in [measure.py](../two-clocks/measure.py) use 2500–7200 Hz
   and 96 samples starting 24 and 48 before the mark separately.
   For pairs 23, 24, 34 take **signed** cross-correlation divided
   by the product of windowed norms. Positive lag means the first
   channel is later. Interpolate at sixteenths of a sample from
   −9 to +9 inclusive by zero padding the 192-point cross spectrum
   to 3072, splitting Nyquist equally between signs.
2. As in [challenge.py](../two-clocks/challenge.py) on channel 3
   choose the first maximum over shifts −32 through 32 of summed
   squared raw first differences at offsets −4 through +3 ending
   at those samples. Take 64 samples from 32 before that new pick,
   3200–7200 Hz. Interpolate the full linear correlation of each
   windowed pair with a not-a-knot cubic spline on the same grid.
3. Abstain on zero norm, clipping in a used window (absolute raw
   value ≥ 1−2⁻²³), any maximum below 0.4, or a B−A separation
   ≤64 samples on any reading. Primary lag is the first signed
   maximum. In a separate ambiguity test admit **every** local
   maximum ≥0.4 including edges, i.e. at least both existing
   neighbours. Never choose a lag by closeness to a prior bearing.

## From time differences to a set of directions

Follow [T-4535's calibration](../two-clocks/frame.py) without
using within-date angles. Use the two T-2986 BLE Parquets and
570 T-3063 common minutes. Subtract 51 s from the 384 file clock
for those minutes. Exclude echo, negative tracks, nonfinite
times and raw direction norm outside (0.88,1.12). Normalize.
For tracks with ≥12 peaks, take 705 minus 384 differences strictly
within 2 s. Use the earliest densest 480-sample half-open window
starting on a difference. Require ≥12 entries and at least twice
the largest window starting more than 1600 samples away. Pair
chronologically without replacement in this window and require
≥12 pairs. Keep links unique at each end. Contrast two links in
the same minute if unit mean directions differ by ≥20° at both
stations. Response is 1500 times the difference of the two
median 384-minus-705 times in seconds. For each device regress
it on the corresponding difference in leveled directions,
using the 281 m horizontal vector minimizing mean absolute error
on 0,0.1,…,359.9° (first minimum). Equal weight per date,
then file pair, then contrast. Exclude the test UTC day. For
384 fit separately before and from 5 November.

Use the T-2986 lengths and tilt exactly. In device coordinates
channel 3 is the origin, 2 at x = a and 4 at y = b in metres.
The fitted baseline points from 384 to 705. For local up vector
w=(sin lean cos toward, sin lean sin toward, cos lean), let e be
normalized device x projected perpendicular to w, f=w×e. Rotate
e towards f by the fitted angle for world x. World y is w
cross that x. Allow ±10° additional common yaw per station.

For an incoming shortest ray pointing back to its source define
q = (1450/c) times its unit vector. With plane delays the three
predictions, in samples, are

    t23 = −16000 a qx / 1450,  t34 = 16000 b qy / 1450,
    t24 = t23 + t34.

Require each within 0.5 sample of an allowed lag in **each**
reading of that peak. This is a new componentwise error model,
different from the six-pair RMS check. Intersect the unions of
closed intervals for each pair. On t23 and t34 use cells of
at most 1/16 sample on the same grid. Keep singleton solutions.
Drop cells with sum outside the t24 union, or lower bound on
qx²+qy² above 1. Let the third coordinate range over both signs
up to the square root of one minus that lower bound. Do not
normalize the observed two components.

## Decision and checks

Enclose the horizontal projections of **all** retained corners
in the shortest bearing arc (round centre to nearest 0.001°
and radius up with 0.002° guard). Lower-bound their norms by
the least projection on its centre. Use zero information for a
peak if the projection can vanish or the arc spans ≥180°. Empty
sets mean abstain. Local bearing differences cancel common yaw.
For angles α,β to the inward baseline at the two stations,
expand each arc by the yaw allowance and take unsigned angles
in [0,180°]. For B's horizontal range R at the first station
use 250 m times the minimum of sin β divided by the maximum of
sin(α+β) over these intervals intersected with α+β ≤180°,
allowing separate extrema. No positive term on a zero denominator.
If no triangle fits, abstain.

Assume an unobstructed, horizontally homogeneous slab, static
isotropic c(z) from 1450 to 1550 m/s. Require shortest direct
rays with conserved horizontal slowness. Scaled time a from A
to X (seconds times 1450) satisfies horizontal range x ≥ a Q
where Q is the horizontal norm of q for A. The
[rotated endpoint bound](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/proof.md)
thus gives the following necessary condition for hearing A by h
ms after B's emission, h ≥ 0. Use the least local horizontal
separation angle φ between A and B. For each station take the
largest signed B−A observed gap g in ms across readings.

    1470 h ≥ 1000 (1450/1550)² (1−cos φ) Q R − 1450 (g+4+25) − 20000.

Allow ±2 ms per time, up to 25 ms late on the initiating path,
20 m body offset and 20 m/s motion. A late path must still
satisfy the assumed direction bounds for the first path. Take
the stronger station then the weaker of the two roles (recompute
with A and B exchanged). Report no positive floor when this
fails at zero. Round floors downward. Repeat changing one factor
at a time to 0.25 or 1 sample, ±15° yaw, 89 m spacing floor,
zero extra delay, or all qualifying maxima. No inferred survey
distance, error probability or reflection assignment.

Require an explicit compatible example for each positive case.
Use level stations 281 m apart at depth 868 m, c=1500, two points
at depths 0–868 m, one common yaw correction at each station
and one emission gap. Require ranges 10–10000 m, horizontal
ranges >0, all three plane delays for all readings in tolerance
and predicted gaps within 4 ms of every observed gap with no
extra delay. Check by direct substitution. Search failure does
not refute compatibility. One example per case suffices. No
continuous track across cases is proposed.

* At −100 and +100 ms shift all marks together within their files.
  A full primary pass on either displaced case 9 defeats specificity.
  Report how many peaks and whole pairs remain eligible on all dates.
* Generate channel signals at the 3 device positions r as
  exp(−s²/128) cos(2π·4300 s/16000), where s is sample offset
  from the mark plus 16000 r·n/1500. Take all eight unit n with
  components (±1,±2,±2)/3, on each array. Require the primary
  intervals to contain the generating lags in every reading,
  with both out-of-plane signs retained. Also require the same
  answer after changing only channel 1. Check on deliberately
  inconsistent delays and verify correlation peaks a second way.

Neither arrival association, echoes, hum, caller identity nor
audibility is settled by a pass. Failure cannot show that one whale
heard another. An earlier pulse could still have elicited a response.
