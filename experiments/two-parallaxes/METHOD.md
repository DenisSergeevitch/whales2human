# Reconstructing the measurements

[T-4953](../../theories/current/two-parallaxes.md) · [First plan](PLAN.md) · [Calculation](PROOF.md) · [Commands](README.md#reproduce)

The earlier plans were recorded in a local repository. This page spells out
the implementation after the results were known. It does not reserve data.

## Which recordings count

Take the 24 rows with shift zero in [T-3326](../ble-missing-middle/cases.csv),
numbered from one in file order. Keep cases 9 and 18, exactly the two with a
published positive [T-4535 layered result](../two-clocks/expected.json) at the
15 ms threshold before adding delay. Do not replace a case. The paired samples
in [echo-cases.txt](../ble-missing-middle/echo-cases.txt) are listed with the
witness first and the target last. Use only a unique A and B at each station.
The header identifies the witness. In case 9 it is 384, in case 18 it is 705.
The devices are AMAR384 and AMAR705. A day and every view of a pair stay together.

The [input ledger](evidence/inputs.csv) gives zero-based half-open sample
intervals, hashes and re-pick shifts. Intervals of the two peaks can overlap.
The same file SHA on two rows represents one recording. The site-overlap
and possible-hum flags are **pair** flags from [frame.py](../two-clocks/frame.py).
The first flags any overlap of either file with a listed T-3198 Blake interval
padded by 54 s on each side. The second drops a pair if the 384 file, including
a possible 51 s earlier start, crosses minute 50 through 55 inclusive of any
hour. The two marks at issue precede the suspect minutes.
The parent screen excludes T-1545 held files. We use no new recordings.

## Four-channel calculation

1. Check the T-3326 hashes against the two audio manifests, four channels,
   16 kHz and 6,400 samples per cut, with the mark at position 3,200.
   Require enough data also for controls at ±1,600 samples. Use the
   [recorder arms](../whale-minutes/recorders.csv) and most recent applicable
   [tilt](../whale-minutes/moved.csv). Channel 3 is the origin, channels
   2, 4 and 1 lie on the x, y and up arms respectively.
2. Use the [T-4535 rule](../two-clocks/measure.py) for each wide-band reading.
   Apply the fourth-order Butterworth bandpass, SciPy SOS forward and backward
   with default padding, to the full cut. B is 2500–7200 Hz, L is 2500–4850,
   H is 4850–7200. A suffix of 24 or 48 specifies how many samples before
   the mark the symmetric 96-point Hann window starts. This B label names
   a band, independently of the A or B source column.
3. Divide each windowed channel by its Euclidean norm, floored at 10⁻¹².
   Use all six correlations in order 12, 13, 14, 23, 24, 34. Positive lag
   means channel i is later than j. Evaluate the real trigonometric
   interpolant of the length-192 padded correlation on the inclusive grid
   −9 to 9 samples by 1/16. Our [implementation](audio_check.py) sums Fourier
   basis terms directly with DC and Nyquist counted once. Choose the first
   highest lag. Fit a vector by QR using the six rows
   (position_j−position_i) × 16000/1500, in metres before scaling.
4. Require every correlation ≥0.4, fitted norm strictly between 0.88 and 1.12,
   RMS residual ≤0.5 sample and absolute raw samples below 1−2⁻²³. Normalize
   the fitted vector. We use the symmetric clipping screen for all bands.
   There is no saturation in these measurements. The original broad and
   centered estimates for each peak and the re-pick relative to the first
   window must agree within 5°. The two original and the two newly picked
   gaps each exceed 64 samples. The [parent replay](../two-clocks/README.md#full-replay)
   checks this selection and the wider 24-case and control panels.
5. P uses the [T-4535 alternative](../two-clocks/challenge.py). At channel 3
   maximize the sum of squared first differences ending at trial−4 through
   trial+3. Search trials 3168–3232 inclusive, first maximum. Filter separately
   at 3200–7200 Hz. Use a 64-point Hann window starting 32 before that maximum
   and a cubic not-a-knot spline of linear correlations at −63 through 63
   integer lags. Keep the same lag grid and fit screen.
6. Level each ray by projecting device x onto the plane perpendicular to
   measured up, normalizing it and taking the cross product of up with this
   axis for the second axis. Subtract the estimated heading from the resulting
   azimuth. The common frame points from 384 to 705. The [lag ledger](lags.csv)
   carries the steering angles in tenths of a degree, arm lengths in millimetres
   and delays in sixteenths of one sample. [geometry.py](geometry.py) verifies
   signed bearings and elevation cells independently from these integers.

### The split-band challenge

Follow [T-4890's test](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/bands-plan.md).
Require both B windows and at least one retained direction per half-band per
peak. Use every accepted direction in those bands, excluding P. A joint cap of
radius at most 5° passes. Require at least three testable peaks per date and no
failed testable peak. For these small caps test the most separated pair's
bisector and, if needed, every equal-dot-product center through three tips.
Also show coverage in each window separately. A failed cap cannot be repaired
by a later peak selection.

Repeat at ±100 ms. For each B24 vector n, simulate a single plane pulse in
each channel at time t=(sample offset + 16000 position·n/1500)/16000 s with
amplitude 0.3 exp(−0.5(t/0.00015)²) cos(2π·4850t). The [rival rule](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/alias-plan.md)
uses the qualifying interior local maximum nearest to the corresponding
broad lag in that window, first in lag order on ties, with height ≥0.4,
strictly above the preceding value and at least the next. Refit all pairs.
Only a changed lag vector gets its own additional ledger row. All three
base-to-base lags remain unchanged by that substitution. The original
and rival readings remain in the enlarged calculation.

## Calibration and clocks

For the [parent heading fit](../two-clocks/frame.py) take the 570 T-3063
common minutes. Subtract 51 s from the start of 384 to locate the corresponding
minute on 705. Use non-echo, nonnegative tracks with finite times, unit-vector
norm error <0.12 and at least 12 retained peaks in the half-open minute.
Use the earliest densest 480-sample half-open window among 705-minus-384
differences with absolute value below 2 s. Require at least 12 hits and twice
the best count for a start over 1,600 samples away. Match in chronological
order without reuse, require at least 12 matches and a unique link at both
ends. Compare two such links if their normalized mean directions differ
by at least 20° on each recorder.

Take 1500 times the difference of their median 384-minus-705 lags in seconds.
Fit that distance to the horizontal difference of the two normalized mean
directions projected on a 281 m baseline. Minimize absolute error with equal
weights per day, then file pair, then contrast. Take the first minimum on
0 to 359.9° by 0.1°, excluding the test day. Separate 384 before and from
5 November. From 285 contrasts in 60 file pairs on nine dates we obtain
288.9° and 172.4° for case 9, 289.1° and 172.0° for case 18 (384 then 705).
The all-day fit used only to demonstrate a common possible geometry is
288.9° and 172.3° for these dates. Repeat after each additional date omission.

Only within-station B-minus-A intervals enter the two-source clock. The
51 s adjustment used in calibration is never added to these intervals.
[The proof](PROOF.md) gives all physical allowances, the directional sign
convention and the bounds. For the enlarged test enclose the least and
greatest signed horizontal angles including L, H, B, P and the rival,
widen each by 6°, and use the same ±10° rotation for both sources at a
station. Within-station differences lose 12° in the adverse direction.
The upper absolute initiating elevation at the short-gap station is the
largest retained one plus 5°. Allow ±64 samples on either measured gap
with the >64-sample gate. The largest positive gap in each forward score
and the least negative gap in reverse are attainable endpoints for these cases.
For the original windows, re-pick and the deliberately wider controls see
[diagnostics](README.md#the-comparisons).
