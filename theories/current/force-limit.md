# How hard must the tag have accelerated?

T-3490 · [#3490](https://github.com/DenisSergeevitch/whales2human/pull/3490)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**In one of two exchanges, both tags conflict with a 2 m/s² cap
under the planned sensor assumptions.** The accelerometer alone is
enough. Knowing the magnetic direction can make the test stronger.
But with unknown gains and unrestricted rotation during averaging,
even a sensor turning in place can produce the same readings. The
published files do not settle which assumptions are safe.

[Plan](../../experiments/force-limit/plan.md) ·
[Extra check after scoring](../../experiments/force-limit/field.md) ·
[Proof, sources and replay](../../experiments/force-limit/README.md) ·
[Checks](../../experiments/force-limit/checks.txt)

## Why this matters for two apparent voices

In [#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461),
different assignments of clicks to sources share identical corrected
arrival times and identical receiver motion. Those receivers fit
pressure observations and accelerate by at most 2 m/s². Could a sensor
at the same point have produced the other measurements in
[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)?

We can test that extra assumption. If the proposed receiver motion
fails, **all assignments sharing it fail together**. This leaves
the original pressure and timing construction intact. See also the
[joint-start](joining-summary.md) and [movement](listener-summary.md)
guides. A tag can rotate or vibrate relative to a whale. We make no
claim about the caller, a listener or how an animal responded.

## Two short stretches of 31 March 2015

An accelerometer feels gravity even at rest. Turning a stationary
instrument can change all three readings without changing their
combined length. The angle to the magnetic field gives a second
test. For motion, one gain and one inclination must explain both
length and angle throughout a window. We allow every sample its
own orientation. The joint test uses only the direction of the
magnetic reading.

Here are the lowest required peak accelerations in m/s², rounded.
The first three columns assume instantaneous, exact measurements.
The last two allow a common nonnegative average, up to 10° from
a reference orientation within each average, and vector errors up
to 1% of gravity and field magnitude respectively. Those last two
are conservative lower bounds. Either can exclude the cap.

| Excerpt and tag | Length alone | Angle alone | Joint | Length with allowances | Joint with allowances |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2092 a | 0.853 | 1.445 | 1.562 | 0.674 | 1.204 |
| 2092 b | 0.939 | 1.659 | 1.736 | 0.759 | 1.378 |
| 2173 a | 2.456 | 1.499 | 2.456 | **2.264** | **2.092** |
| 2173 b | 3.760 | 2.749 | 4.031 | **3.559** | **3.655** |

The [joint prediction](../../experiments/force-limit/primary.txt)
passed on the deposited numbers. These are 1,385 samples per tag
in the first excerpt and 1,149 in the second. Some accelerometer
extrema were known before planning. Removing this previously studied
date leaves no acoustic examples.

**Three samples set the 4.031 bound** on b, at 27,659.9, 27,660.1
and 27,660.2 file seconds. Omitting any one whole second still
requires at least 3.39 m/s² under the instantaneous interpretation.
On a, removing second 29,156 drops the bound to 1.61 m/s².
Moving the magnetic lookup one sample either way leaves both
exclusions. First averaging vectors over disjoint half seconds
drops the instantaneous calculations to 0.86 and 1.03 m/s².
That sensitivity cannot reconstruct the original recording filter.

Passing a general bound cannot clear a particular trajectory.
For the **specific #3461 paths**, even the best scalar gain leaves
the following worst errors assuming instantaneous readings.
The angle entries are lower bounds. The second and third rows
use different proposed tracks for the same observation window.

| Tracks | Length error a / b, m/s² | Angle error a / b |
| --- | ---: | ---: |
| 2092 | 0.94 / 1.50 | 7.64° / 8.74° |
| 2173 | 2.86 / 2.97 | 8.32° / 16.09° |
| 2173 with third source | 2.48 / 2.94 | 6.90° / 16.09° |

## Do the error assumptions themselves hold?

**The magnetic amplitude on a already breaks the 1% budget** in
both excerpts if its gain is constant. Even allowing 10° of rotation,
the ratios of largest to smallest field readings give rounded
minimum errors of 1.05% and 2.06% in field units. On b the
corresponding values are 0.82% and 0.41%. This test is necessary only.

As a post hoc illustration, raise both errors to 2.5% at 10°.
All four magnetic amplitude ratios now pass. In 2173 the lower
bounds using only acceleration length are still 2.12 and 3.41 m/s².
The joint bounds alone drop to 1.80 and 3.36. With larger error
allowances the two-sensor inequality can lose more than the simpler
test. At 20° and 2% only b still excludes the cap.

## Does magnetic direction add information elsewhere?

In [4,657 other two-minute blocks](../../experiments/force-limit/controls.txt)
from 21 tags on 13 reused dates, length alone excluded the cap
in 153, angle alone in 160, either in 234 and the exact joint test
in **284**. In 50 blocks the two separate checks both passed
while their combination failed. For example, in sw14_106a from
22,560 to 22,680 s the three bounds were 1.57, 1.94 and 2.05 m/s².

| Blocks | Total | Exact joint exclusions | Joint with allowances | Of these, magnetic amplitude passes |
| --- | ---: | ---: | ---: | ---: |
| All at ≤25 m | 1,359 | 35 | 17 | 4 |
| All at ≥100 m | 2,853 | 235 | 152 | 90 |
| Other | 445 | 14 | 8 | 2 |
| Total | 4,657 | 284 | 177 | 96 |

Magnetic amplitude alone fails the main allowances in 1,022 blocks.
On the three tags with [known sign issues](../../discoveries/compass-repair.md),
using the unrepaired axes raises the exact joint count from 58 to
654 of their 718 blocks. Correcting either sensor gives the same
angles. These checks cannot decide which sensor to correct.

Of 6,138 complete blocks, attachment margins remove 1,462, proximity
to the excerpts 11, clock skips 3 and pressure faults 5. No other
invalid blocks remained. Giving equal weight to 11 recording groups,
the exact joint exclusion rate was 6.09%, ranging 5.47–6.48% when
one date or one group was left out. With allowances it was 3.40%
(2.92–3.74%), or 1.92% (1.39–2.12%) also requiring a magnetic
amplitude pass. These are descriptive checks on [#1888's panel](dip-lag.md).
The dates can share individuals. Nothing here establishes that the
acoustic events caused the accelerations.

## What would settle it?

The [four-sample construction](../../experiments/force-limit/README.md#four-equal-taps-can-hide-zero-point-acceleration)
shows why the missing information matters. Without a bound on
rotation or gain, four equally weighted rotations per reading
suffice to reproduce any finite sequence of both vectors with zero
translational acceleration at the sensor point. This is a limiting
case for the sensor data alone. It makes no attempt to fit pressure.

Check the calibration files, filter coefficients, channel timing
and motion through each filter interval independently. Then test
the receiver trajectories under those constraints. No calibration
of the same shared motion can by itself identify a voice.
