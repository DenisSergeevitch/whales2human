# T-3794 · Can a moving source fool a direct-versus-echo comparison?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#3794](https://github.com/DenisSergeevitch/whales2human/pull/3794)
· [Plans, proof and replay](../../experiments/moving-bottom/README.md)

**Yes in a controlled example.** A single transmitted pulse with
a later copy from the seabed can pass the pulse-spacing comparison
when the animal moves between measurements. Extra readings can
expose the imitation. We found no reason to reclassify any recorded
track as a seabed bounce.

## What is being checked?

[@rskvazh's T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412)
used 200 kHz deep recorders in two oceans. A click arrives directly
(D) and after reflecting at the sea surface (E). A second pulse
inside the click may reflect the size of the whale's head. But each
arrival can itself be followed by a copy from the bottom. That delay
depends on the angle of incidence. At one source position the two
bottom delays are expected to differ. The parent comparison uses
**different times** to avoid measuring the same click twice.

We reproduced the published comparison on the pinned
[track table and credits](../../SOURCES.md#s3794t-disjoint-half-pulse-measurements).
Of 561 tracks, 357 missed the paired quality threshold. Of the 204
remaining, 129/154 Atlantic and 43/50 Pacific agreed to 0.15 ms.
One eligible orientation per track uses D from the first half and
E from the second, or the reverse. The higher minimum quality wins.
We studied those 172 agreements. All three waves were already used.

## How much motion could we exclude?

Assume a flat seabed 20 m below the receiver, constant 1,500 m/s
sound speed and one source moving at most 10 m/s. Allow ±0.25 ms
per reported spacing and a 1 ms allowance on the surface delay.
A spacing must represent a physically possible bottom delay somewhere
in its half. An aggregate spectral estimate need not satisfy this
assumption. The [first plan](../../experiments/moving-bottom/plan.md)
derives necessary inequalities without knowing source range, depth
or which click provided the reading.

| Bottom model excluded by | Atlantic, 129 matches | Pacific, 43 matches |
| --- | ---: | ---: |
| No movement, range scenario | 129 | 43 |
| Motion, median delay alone | 33 | 1 |
| Motion, additionally bound delay at both readings | 120 | 22 |
| Also check clear direct and echo readings from the same half, after the score | 121 | 25 |

The **median-only prediction failed**. We required at least 75%
exclusion in each ocean, also dropping each week or deployment.
Removing one week gives 20.0–32.6% and 0–2.8% respectively. Giving
each week equal weight gives 20.9% and 2.6%. Failure of a bound
does not show that a trajectory exists.

The stronger scenario requires the surface delay at each representative
position to be at least the listed median minus the listed drift
minus 1 ms. Drift is the range **after median filtering**. An
individual reading can fall outside it. This assumption makes a
large difference, especially in the Atlantic. With 20 m/s motion,
±0.50 ms per spacing and 2.01 s extra in the time budget, the
median alone excludes 2 and 0. Adding the delay constraint gives
98 and 6, then 106 and 9 with the same-half check.
[Counts, omissions and lines](../../experiments/moving-bottom/result.txt)
· [Same-half comparisons](../../experiments/moving-bottom/forward.txt).

## Try to fool the actual readout

Seven constructed Pacific trajectories respect 10 m/s and reproduce
the two chosen endpoint spacings, number of pairs, duration, median
surface delay and smoothed delay range. They occupy four files
on four dates. Four are from a single file on 18 August 2008.
No trajectory of this prescribed form worked in the Atlantic.
**The motion is deliberately uneven.** As specified in the
[original construction](../../experiments/moving-bottom/plan.md#constructive-countercheck),
the source stays still for the first and last floor(n/4)+1 emissions
at the respective endpoints. It moves between them over the middle
part only. This protects both halves' median delays. The speed bound
places no limit on acceleration. The examples do not establish
agreement at steady speed or for a smooth, measured dive.
[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3794#issuecomment-8123070544)
pointed out this dependence and compared steady paths at the same
endpoints after seeing the examples.

We then wrote a [forward test](../../experiments/moving-bottom/forward-plan.md)
on the seven deliberately selected examples. We synthesized one
pulse per emission with the computed travel times, direct and
surface arrivals and a half-amplitude bottom copy of each. Known
onsets were supplied. We measured **all** cuts in each half and
let the reconstructed T-3412 primary estimator choose which halves
to compare.

| Controlled input | Cross-half agreement at quality ≥2 |
| --- | ---: |
| Moving source with bottom copies | 6/7 |
| Same bottom model with initial position held | 0/7 |
| Moving source, no bottom copies | 0/7 |
| Moving source with two internal pulses 6 ms apart, no bottom copies | 7/7 |

The same six lines (52, 54, 55, 285, 313, 542) recover the real
orientation and both selected lags within 0.25 ms. Line 50 passes
only if the observed orientation is imposed. The synthetic readout
chooses the other orientation. [Keeping the recorded median click
gap as well](../../experiments/moving-bottom/pace-plan.md) gives
[the same six successes](../../experiments/moving-bottom/pace.txt).

**A way to break the tie.** Six of the seven original rows have
further clear half-readings. Every one of those ten readings falls
outside even the conservative range for its constructed path.
This rejects those particular paths, including five of the six
synthetic successes. To screen other paths, add the minimum travel
needed within each half with both readings clear. This excludes
four more of the 172 tracks under the nominal delay-range scenario.

## Line 54, the remaining example

At a receiver depth of 1,280 m, 138 paired arrivals span 112.62 s.
The published D1 and E2 read **8.80 and 8.78 ms**. Our synthetic
disjoint pair reads **8.80 and 8.78 ms** from a single emitted
pulse plus bottom copies. Its source moves from range 3,458 m,
depth 91 m to range 3,986 m, depth 90 m. The speed bound is
9.36 m/s, or 8.09 m/s with the median-gap schedule.

The two *other* synthetic readings are **7.74 and 9.96 ms**.
The recorded D2 and E1 are 8.82 and 8.34 ms with qualities 1.803
and 1.074. Neither clears 2. We cannot infer that these readings
would support the example if remeasured. Their low qualities,
the real loudness changes and the complete arrival sequence are
not reproduced. This demonstrates a failure mode of an estimator
given chosen arrivals. The experiment does not estimate how often
it happens in the field or test the initial detection and tracking.

## What to measure next

On an unused track, record receiver height and motion, sound speed,
bottom slope and independent source position. Retain the direct,
surface and later arrivals with their uncertainty. Estimate
pulse spacing on short intervals within **both** paths before
crossing the halves. A bottom copy must move with the measured
grazing angle. A stable internal spacing can persist while this
predicted delay changes. Seabed shape, sound-speed gradients,
paired-peak errors and different trajectories remain open.
No biological replication, identified caller, listener result
or progress change.
