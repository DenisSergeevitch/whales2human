# Do the fixed examples also predict the raised microphone?

29 December 2026 · T-4961 · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory challenge after the base fits.** At 2 m/s I predict
that at least one repeated-leader example and one changing-leader
example will still pass on their existing common clock and headings.
Freeze [worlds.json](worlds.json) and [readings.json](readings.json)
before comparing to channel 1. Check all three constructions with
no refit. Also report the 4, 6 and 10 m/s examples separately. No
substitution for the 2 m/s result. This tests these witnesses only.
Losing one or all of them does not eliminate their emission orders.

The base errors around 0.17 sample are known. Channel 1 was omitted
from this joint fit but used for selection, prior directions,
track links and heading training. [T-4535](../two-clocks/measure.py)
and its [challenge](../two-clocks/challenge.py) already used these
waveforms on all four sensors. T-4890's frequency test covered
different dates. This is a check on omitted equations, with no new
recordings, hidden date or independent evidence of a direct path.

## Score without changing the examples

Use only the [T-4935 cuts and lag rule](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/plan.md)
for 30 October 2019, cases 1 and 3. For each original tick in
readings.json read [tick−3200,tick+3200) at 16 kHz. Use channel 1
against 2, 3 and 4. Reproduce all 72 base lags before scoring.
Keep the two 96-sample Hann views at tick−24 and tick−48
(2500–7200 Hz, Fourier interpolation) and the 64-sample view at
the stored channel-3 repick minus 32 (3200–7200 Hz, cubic spline).
Use the same fourth-order zero-phase filters, signed normalized
correlations on −9 to 9 at 1/16 sample, earliest maximum on ties.
A raw magnitude ≥1−2⁻²³ in any used window, zero norm or maximum
below 0.4 makes the full test incomplete. Report missing readings.

With local 3 at zero use 2 at (a,0,0), 4 at (0,b,0) and 1 at
(0,0,h). In mm (a,b,h) is (488,490,499) for 384 and (487,488,504)
for 705 per [T-2986](../whale-minutes/recorders.csv). Transform metre
vectors by the stored matrix then the fitted world yaw (positive
counterclockwise about world up). Let d be
the source point minus the station origin, u its unit vector and
r the transformed offsets. For each j = 2,3,4, predict t1 minus tj
in samples by both

    (16000/1500) (rj − r1) · u
    (16000/1500) (||d − r1|| − ||d − rj||).

Require both predictions within 0.5 sample of the **same** observed
winner on every curve. Report worst errors per pulse and fitting
pattern. There are eight local pulses, one extra delay component
per pulse and 72 dependent readings. Also report pair 13 alone,
each centering alone, 0.25 and 1 sample, and all local maxima ≥0.4
including edges. Use the same alternative peak for both predictions
within each curve. As a specificity control flip only h to −h.
A passing mirrored example leaves the vertical sign unresolved there.

## Can a raised-channel delay or placement error explain failure?

Let l and g be the smaller and larger prediction for one curve.
An additive channel-1 bias in samples must lie in
[p−l−e, p−g+e] for observed lag p. Intersect over all curves at
one station, taking a union over admitted peaks within each curve.
Use e = 0.5, then e = 0.5 + 16000 × 0.01 / 1500 to allow a
10 mm vector displacement of the raised element by the triangle
inequality. The stress size has no survey calibration. Test
a shared bias across both examples of any surviving contrast.
Empty intersection excludes that repair with fixed sources and
base. Nonempty is only necessary for a physical displacement.
These checks cannot rescue the primary prediction.
