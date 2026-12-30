# Two arrays hear A first. Either source could have clicked first.

T-4935 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

On 31 October 2019 two pulses arrived **231 and 6.75 ms apart**
at two Blake Escarpment stations. In two [explicit examples](models.py)
with the same clocks and orientations, A was emitted **118.371 ms
before B** or **51.994 ms after B**. Both reproduce the recorded order,
timing and three-sensor delays within the stated tolerances. We
found this ambiguity on all five selected pairs, separately.

The same partial data can answer a narrower question. On 31 October,
under the [propagation and measurement assumptions](bound.md), **neither
pulse could reach the other emitter until at least 22.485 ms after
that emitter had already clicked**. This still allows an extra
25 ms on the initiating path. The result needs a heading calibration
and a spacing assumption. It cannot establish the presence of two
animals, identify the first paths or tell us what either animal heard.

[Measurements and controls](result.txt) · [Replay and credits](reproduce.md) ·
[What remains open](../../theories/current/three-sensors.md)

## Why remove one hydrophone?

[@astandrik's T-4535](../two-clocks/README.md) measured the two
arrays with four hydrophones each. The stronger timing calculation
in [T-4890](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/README.md)
left a 15 ms exclusion even at +25 ms for one pair. At one of its
peaks two accepted directions were **31.3862° apart**. Three disputed
[delay choices](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/bands.md)
involved raised hydrophone 1. The remaining sensors are coplanar.
Can they suffice locally? We asked this after seeing the disagreement.
We kept all five measurable same-order examples from 24 close cases.
No new encounters or population denominator.

The [plan before extraction](https://github.com/weals-theater/whales2human/blob/734fa0b35f499c46477861bbc3d1612bed2c8805/experiments/three-sensors/plan.md)
requires a two-way floor above 15 ms on case 9, compatible
positions and controls. **The full prediction failed as written.**
An amplitude mistake made all 16 synthetic pulses clip at channel 3.
We [reported the error](https://github.com/weals-theater/whales2human/blob/f86f566619defed1a07afc6381875f8cb076caca/experiments/three-sensors/simulation.md)
before computing field lags. Repeating at half scale, all 16 passed
with maximum error 0.06317 sample. Field criteria did not change.

## What three base channels constrain

Read 2, 3, 4 from eight [NOAA recordings](https://doi.org/10.25921/0ysj-0c90).
For each peak measure three pair delays in two broad-band windows
and one separately picked window. Intersect the intervals across
readings, allowing ±0.5 sample on **each** measurement. Keep the
out-of-plane component free under the speed limit, including both
signs. Level the tilted sensor plane with T-2986 metadata and
estimate heading on other dates with T-4535. The [derivation](bound.md)
uses horizontal slowness directly in a layered-water time bound.

For case 9 these are bearing arcs in degrees relative to the
384→705 baseline before common yaw uncertainty. The last two
columns give lower bounds in metres.

| Station | A | B | Minimum local separation | Horizontal range to B | Extra path via B, scaled by 1450 m/s |
|---|---:|---:|---:|---:|---:|
| 384 | 141.764 ± 12.667 | 57.739 ± 7.240 | 64.118° | 295.339 | 121.446 |
| 705 | 141.745 ± 7.106 | 66.568 ± 5.274 | 62.797° | 245.787 | 104.981 |

For A reaching B, station 705 gives the useful limit. The largest
gap there is 6.8125 ms after re-picking. Allow another 4 ms across
the two marks, 25 ms delay, 20 m body displacement and 20 m/s
motion. The residual lower bound is 22.485 ms. In reverse, station
384 gives 211.875 ms. These limits concern arrival time. They
cannot measure a biological response latency.

| Date and case | Default | 0.25 sample | 1 sample | Yaw ±15° | Spacing ≥89 m | No extra delay | All peak choices |
|---|---:|---:|---:|---:|---:|---:|---:|
| 30 Oct · 1 | — | — | — | — | — | — | — |
| 30 Oct · 3 | — | — | — | — | — | — | — |
| 31 Oct · 9 | **22.485** | 68.666 | — | 5.085 | — | 47.145 | 22.485 |
| 1 Nov · 18 | — | 8.691 | — | — | — | 9.439 | — |
| 11 Nov · 24 | — | abstain | — | — | — | — | — |

Floors in ms, rounded down. A dash means no positive floor.
Change one condition at a time. Default baseline ≥250 m, common
yaw ±10° per station, extra delay 25 ms, speed 1450–1550 m/s
in horizontal layers. The last column admits any signed local
correlation maximum ≥0.4 per reading. Case 24 lacks a verified
quarter-sample example here. No inference of impossibility follows.
The tolerances are assumptions without calibrated coverage.

## What is still ambiguous?

**Opposite orders.** After seeing the lags we [asked a second
question](https://github.com/weals-theater/whales2human/blob/4c8c9f3ba3b72e6fbeee881dfb492f2e88fde2bb/experiments/three-sensors/order-plan.md).
Keep two level receivers 281 m apart at depth 868 m, sound speed
1500 m/s and no extra delay. Can two different pairs of source
positions reverse the emission order by ≥50 ms each way? For each
case the [positions](models.py) give two examples with one shared
pair of yaw offsets **and** the same relative clock setting. Both
plane and exact spherical lags meet the limits. Each world has
one free epoch for the whole event.

| Case | B−A emission time in ms, first example | Second | Largest lag error, samples | Largest mark error, ms |
|---|---:|---:|---:|---:|
| 1 | +51.999 | −51.998 | 0.152 | 0.349 |
| 3 | +166.291 | −51.998 | 0.123 | 0.152 |
| 9 | +118.371 | −51.994 | 0.221 | 0.246 |
| 18 | +51.996 | −51.997 | 0.125 | 0.087 |
| 24 | +804.696 | −50.929 | 0.346 | 1.190 |

Errors rounded up. In case 9 A moves about 176 m between the
two hypothetical positions. The extra travel to the recorders
can account for the order change. [Direct substitution](examples.py)
tests the 36 local lags and eight mark times in each example.
The original marks serve both 96-sample readings. These examples
need not match channel 1, exact waveforms or a continuous track.
They show that these measurements allow opposite orders even
in homogeneous water.

**Other minutes.** We [froze both examples and the clock
check](https://github.com/weals-theater/whales2human/blob/751d31257edbd9a04a4619f76a41a14906b6df37/experiments/three-sensors/clock-plan.md).
Under the same geometry and ±2 ms per mark, a linked train's
median 705-minus-384 time must be within 281/1500 s + 4 ms of
the clock difference. Six links on 31 October in two earlier
minutes allow −50.088 to −49.918 s after intersection, rounded
to milliseconds. The examples use −50.0465 s. Shifting by ±0.25 s
or ±1 s fails, as does taking the −51 s search centre literally.
There is no later minute to check a clock change. Cases 18 and 24
also meet this necessary condition. Cases 1 and 3 share a file pair
and only one other minute qualifies. Their example clocks differ
by 26.196 ms. We make no joint fit across those two events.

## Limits on interpretation

* The two original dates with a positive result in the earlier
  layered check, cases 9 and 18, both carry a possible hum flag.
  Excluding those files removes the present positive floor.
  The T-3198 reuse mask removes case 18, leaving 9. Case 24 has
  only two other dates to fit 384 after the tilt change.
* None of the ten pairs displaced by ±100 ms has four usable
  peaks. Seven of 20 individual locations at −100 ms and four of
  20 at +100 ms still pass the signal screen. Nearby sound remains
  possible. The controls do not estimate an error rate.
* The shared timing bound concerns those two particular pulses.
  A wrong cross-station link, undetected first path or reflection
  can defeat the model. Selection, track construction and training
  already used all four channels. Nothing here excludes a reaction
  to an earlier signal, a shared activity change or a single source
  recorded on multiple paths.
