# Can the same source lead twice?

T-4961 · [#4961](https://github.com/DenisSergeevitch/whales2human/pull/4961) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**One track can lead twice, either one. The lead can also change.**
All three possibilities fit the same two lander clocks, array
orientations and 144 local timing measurements, with each proposed
source moving at most 2 m/s. The data come from two pairs of clicks
about 40 s apart in the **same** two Blake recordings on 30 October
2019. They were selected earlier. The tracks have no confirmed
animal identities.

[Decision before joint fits](plan.md) · [Constructions](worlds.json)
· [Substitution](verify.txt) · [Fourth sensor](raised.md)
· [Motion bound](radial.md) · [Four-channel refit](refit.md) · [Source and replay](replay.md)

## Which pair of clicks belongs to which track?

Both recorders registered A before B in each case. The A and B
labels follow the arrival order within each pair, not the same
track through time. [Re-reading the original witnesses](links.md)
and using the proposed [T-3326](../ble-missing-middle/README.md)
links gives this assignment.

| Pair | A | B | B−A at 384 | B−A at 705 |
|---|---|---|---:|---:|
| 1 | X | Y | 162.9375 ms | 7.6250 ms |
| 3 | Y | X | 7.4375 ms | 178.5625 ms |

X is track 3 at lander 384 and 7 at 705. Y is 1 and 5.
[Previous examples](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/README.md)
allowed either emission order separately but differed in their
relative file offset by 26.196 ms. Simply connecting those examples
would change clocks partway through the recording.

Here use one clock offset and two orientation corrections for
both events **and** all possibilities at each tested speed limit.
A source travels in a straight line between its two emissions.
Only the endpoints have measured acoustic constraints. Additional
clicks in between are not assumed to lie on those lines.

## Three ways the same two recordings could arise

Let g be emission time of B minus emission time of A in each
pair. A plus sign means A emitted first. Require at least 50 ms
between emissions. At the planned 4 m/s cap, all three examples
below use 705 minus 384 clock offset −50.900895 s and yaw corrections
+0.728° and −5.031°, rounded. Use [the stored coordinates and times](worlds.json)
for the calculation.

| Signs | Earlier track | g1, ms | g3, ms | Speed X, m/s | Speed Y, m/s | Largest base error, samples |
|---|---|---:|---:|---:|---:|---:|
| +,+ | X then Y | 152.32 | 163.80 | 3.953 | 3.891 | 0.144 |
| +,− | X twice | 162.40 | −50.68 | 3.676 | 2.683 | 0.144 |
| −,+ | Y twice | −50.67 | 171.79 | 3.043 | 3.102 | 0.158 |
| −,− | Y then X | | | | | Excluded by timing |

All keep the 16 original and re-picked mark times to within
1.344 ms apiece. Other [direct substitutions](verify.txt) give
the same three choices at 2 m/s and all four at 6 and 10 m/s.
These are alternative configurations of four pulses, not 14
independent observations. The full prediction in the plan holds.

## Why is just one combination excluded?

Write T_X, T_Y for the time from one **emission** of a given
track to its next studied emission. With X going from A1 to B3
and Y from B1 to A3, subtraction gives

    T_X − T_Y = g1 + g3.

A stationary receiver with mark error at most 2 ms records an
interval D. In a stationary medium, append the source's movement
to the fastest path in either direction. If v bounds source speed
and c bounds propagation speed below, the travel-time change is at
most vT/c. Thus the emission interval lies between

    (D − 4 ms)/(1 + v/c) and (D + 4 ms)/(1 − v/c).

Take the intersection for both stations and both choices of each
mark. Absolute recorder offsets cancel. At 4 m/s and c = 1500 m/s
the [timing calculation](kinematics.txt) permits a difference
T_X − T_Y from −36.366 to +393.550 ms, rounded outward.
Two negative gaps of at least 50 ms would require −100 ms or less.
No search over range, orientation or heading can fix that deficit.

The exclusion survives c = 1450 m/s, ±5 ms mark errors or ±50 ppm
rate error separately. It disappears from this bound at 15 ms
minimum separation. Exchanging the two remote arrivals in either
case or both preserves the exclusion in this calculation. Following
A into A instead changes the equation to g1−g3, and now the two
mixed signs fail. At 2 m/s the latter links fail even without
a sign requirement. This diagnostic depends on association.

## Can two additional checks distinguish the possibilities?

**Other clicks.** Remove five seconds on either side of every
target mark before matching. [Both track links survive](links.txt)
in each of minutes 0 and 1 without qualifying rivals on those IDs.
Fourteen unique link medians in three minutes permit offsets from
−51.00949 to −50.87154 s. All example clocks pass. Moving any by
±0.25 s or ±1 s fails. The original −51 s search center passes too.

**Raised sensor.** After fitting the three base sensors, we
[froze all 14 examples](https://github.com/weals-theater/whales2human/tree/4dd1b50f6eed912f5b94a34c6754096be04854c8/experiments/two-turns)
and [asked about channel 1](raised-plan.md). All fit all 72 additional
delays to half a sample without refitting a single parameter.
At 2 m/s the largest error is 0.405 sample. Reversing the mounting
height fails. **None** of the fixed examples fits all raised pairs to
a quarter sample, though all meet that tolerance on the base. These
are omitted equations from the selected clicks. All four microphones
had contributed to selection, tracking and calibration.

## How precisely can the base measurements constrain the fourth choice?

In a [separate follow-up](threshold-plan.md), we tightened the
speed bound. At 705 the smallest admitted X interval between
arrivals is 40470.5 ms, the largest Y interval 40291.5 ms. With
x = v/1500 and the 50 ms rule we need

    40470.5/(1+x) − 40291.5/(1−x) ≤ −100,
    equivalently 100 x² + 80762 x ≥ 279.

The [limiting construction](radial.md) moves X directly away from
705 and Y directly towards it. Four 705 time errors reach 2 ms
exactly. For the **three base sensors** the smallest possible speed
cap for (−,−) is **5.181870… m/s** at half a sample. One calibration
admits that endpoint as well as three other orders below 2 m/s.
With a 15 ms minimum gap the limit is **3.881772… m/s** and all four
orders fit below 4 m/s. At a quarter sample exact equality fails but
there are constructions within 0.000006 m/s of both limits. The
precision is in the model, not the animal's speed. The new endpoint
constructions were not part of the frozen fourth-sensor check.

The attempt to construct examples at the nominal −51 s offset failed.
[A separate projection inequality](replay.md#why-the-search-center-is-too-early)
shows why that value fails under the stated geometry even though the
neighboring times alone allow it.

## Could a change in position rescue the quarter-sample fit?

**Yes.** After the frozen check we [registered a new search](refit-plan.md).
With all four channels, the [new examples](refit.md) at 2 m/s fit
the same three orders within **0.23527 sample**. A one-eighth tolerance
excludes all orders from disagreement between the views of A1 alone.
At half a sample the two radial examples also fit all four channels,
extending the exact speed thresholds above. Each calibration allows
the other three orders too. We did not establish whether the
quarter-sample upper speed brackets extend beyond the base.

## What remains untested?

The argument needs the proposed links and first arrivals. A different
path, an echo mistaken for a second source, an abrupt change in clock
rate or a calibration fault can break it. A common stimulus could
prompt both trains. All windows reuse the same deployment. This
does not establish that either emitter heard the other, that the
two emissions are answers, or that a particular whale led. Surveyed
stations, a timed beacon and an independently linked intervening
track would challenge these examples directly. For a different
question about the time available for hearing, see
[T-4535](../two-clocks/README.md) and [#4953](https://github.com/DenisSergeevitch/whales2human/pull/4953).
