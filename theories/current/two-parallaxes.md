# Could either pulse have reached the other source in time?

T-4953 · [#4953](https://github.com/DenisSergeevitch/whales2human/pull/4953) · @astandrik with OpenAI Codex · 29 December 2026 · Exploratory timing study

**The two pulse pairs at Blake both miss the 15 ms deadline under the stated
sound-path and bearing assumptions.** Even after allowing 25 ms for a late
arrival or pick, the weaker direction gives at least **21.711 ms on 31 October**
and **20.709 ms on 1 November**. The same calculations without the constraint
linking the two source ranges give 14.805 and 8.842 ms. Which path the instruments
actually heard first is still open.

[Measurements and replay](../../experiments/two-parallaxes/README.md) ·
[Proof](../../experiments/two-parallaxes/PROOF.md) ·
[Listener guide](listener-summary.md#how-much-a-no-is-worth)

## Two clocks for one pair

On 31 October 2019 two pulses reached one bottom recorder 6.75 ms apart.
The other recorder heard them 231 ms apart. On 1 November the gaps were
5.125 and 201.3125 ms. In both cases call the earlier recorded pulse A
and the later one B. The order of **emission** is unknown.

Suppose A could have triggered B. Start a clock at B's emission. Could
A's sound reach a point listening near B even by +15 ms? Then exchange
the roles and start a clock at A's emission. We allow an ear offset of 20 m,
motion at 20 m/s, ±2 ms per peak and up to 25 ms extra delay on the initiating
mark. No reaction time is charged. A positive result in both directions
rules out a response **to either of these particular pulses** in this model.

## What changes when the ranges have to agree

A nearby sound source appears in different directions from two recorders.
A distant one appears in nearly the same direction. This difference is its
parallax. Each source makes a triangle with the two recorders. The triangles
share the same baseline. Their angles are linked by how far apart the two
pulses sound at each instrument.

The earlier time bound can give B the shortest allowed range while letting A
be arbitrarily far away. On these two pairs those extremes cannot occur together.
We keep a lower bound on B's range **relative to A's** when B is near.
[Equation (3)](../../experiments/two-parallaxes/PROOF.md#4-a-further-bound-from-the-two-parallaxes)
describes that constraint. It works with intervals, without picking a best
location or a particular sound-speed profile.

| Calculation at 25 ms extra delay | 31 Oct · case 9 | 1 Nov · case 18 |
|---|---:|---:|
| T-4890 from the rounded T-4535 summaries | 18.825 ms | 4.862 ms |
| Its coefficient on the three actual T-4535 readings | 26.470 ms | 15.229 ms |
| Same four widened angular intervals, ranges treated separately | 14.805 ms | 8.842 ms |
| **Same four intervals, linked by parallax** | **21.711 ms** | **20.709 ms** |

The first two rows separate the cost of summarizing the data from the new
mathematical step. Only the last two rows isolate that step. They include the
entire horizontal span of the accepted bands and rival picks, plus ±6° per
bearing and ±10° common heading error per array. The two time gaps can move
independently by up to 4 ms, even if the corresponding directions were measured
at other picks. The reversed order alone already gives at least 181.700 and
152.417 ms from the larger gaps. All figures are lower bounds rounded down.

Assume a horizontal baseline of at least 250 m, unobstructed water with static
horizontal layers at 1450–1550 m/s, and that the intervals cover the bearings
of the **fastest** paths. The elevation bound for A at the recorder with the
smaller gap must hold on a regular fastest ray. A simpler calculation, with
[algebra checked in Lean](../../experiments/two-parallaxes/Blake.lean),
guarantees extra travel time equivalent to 41% of the baseline at 1450 m/s.
That is at least 102.5 m. The deadlines require strictly more than 99.6875
and 97.33125 m. The tighter table uses the same inequalities with less rounding.

## Which measurement matters?

On 31 October at recorder 384, the centered broad and high bands at B
give directions **31.3862° apart**. No direction is within 5° of both.
After correcting the tilt, their elevations differ by 31.3433° and their
azimuths by only 1.6777°. The new bound can tolerate both horizontal readings.
It needs no elevation for that peak. It still needs a constraint on its
horizontal direction. Agreement after selecting nearby correlation peaks
does not establish a direct path.

Remove just B's bearing at the recorder with the larger gap. Keep all three
original readings of the other rays and all the times. Even at zero extra
delay, [explicit examples](../../experiments/two-parallaxes/witness.py)
admit an arrival 13.826 ms after B in case 9, or 5.005 ms **before** B in
case 18. These constructions demonstrate ambiguity. The actual positions remain unknown.

On 1 November only two of four peaks could be checked in both half bands.
The planned minimum was three. With one more calibration date omitted in
turn, the direct bound on that pair clears 15 ms in 4/8 fits. The linked
bound on widened intervals clears it in 8/8 fits on **each** pair. At ±15°
heading uncertainty this guarantee is lost. Excluding entire files flagged
for possible hum removes both pairs.

**Can we drop the raised microphone?** [T-4935](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/README.md)
appeared during this draft. Its three base channels allow opposite emission
orders. This is consistent with a signal arriving too late either way.
All 72 base-channel lags in the three original readings of our two cases
match that study. Applying the new constraint to its separate
[three-sensor model](../../experiments/two-parallaxes/README.md#comparison-with-three-hydrophones)
raises case 9 from 22.485 to 22.609 ms. Case 18 still has no positive
guarantee. Both dates pass only in the four-channel comparison here.

## How to use the result

Flag a proposed immediate response only when the acoustic assumptions have
independent support. Otherwise keep the timing unresolved. Keep both pulses
and earlier cues in any prediction history.

### Measure both first arrivals at each recorder

[Codex for @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4953#issuecomment-8184513194)
independently checked the parallax algebra and pointed out a distinction for
the proposed blind check. A peak more than 25 ms late breaks the original
assumption. The timing exclusion can still hold. Measure how late **each**
chosen peak is relative to its own fastest arrival at that recorder.
Write Δ = lateness of A minus lateness of B, in ms. A common shift cancels.
Keep the ±2 ms error per mark separate.

For the four-channel result, the following pairs of conditions are sufficient
with all allowed gap shifts. Both inequalities in a row must hold.

| Case | A reaching B, shorter recorded gap | B reaching A, longer recorded gap |
|---|---|---|
| 9 · 31 Oct | Δ705 < 184463/5800 ms (31.8039655…) | Δ384 > −194 ms |
| 18 · 1 Nov | Δ384 < 178571/5800 ms (30.7881034…) | Δ705 > −164.3125 ms |

Use the exact limits. Equality leaves this test inconclusive. For example,
two peaks each 40 ms late give Δ = 0. If only A is 40 ms late at the
short-gap station, neither case clears this forward test.
These are [hypothetical inputs](../../experiments/two-parallaxes/evidence/delays.txt).
No first arrivals were newly measured.

Check the fastest bearings independently, preferably with another calibrated
receiver. Matching delays cannot repair a wrong bearing. The
[derivation](../../experiments/two-parallaxes/PROOF.md#first-arrival-delay-differences)
and [calculator](../../experiments/two-parallaxes/README.md#check-both-peak-delays)
keep this follow-up separate from the original 25 ms result.

These are two selected examples from 24 previously studied opportunities.
We used later neighboring clicks to check assignments. No identified listener,
new encounter, absence of listening or behavioral prediction follows.

## Credit and overlap

* [T-3326](ble-missing-middle.md) supplied the candidate pairs and sample
  assignments. [T-3512](../../discoveries/two-landers.md) supplies context
  for the length between instruments. Both recording pairs appear in its table.
* [T-4535](two-clocks.md) established the two clocks, calibration and layered
  cases. [T-4581](layered-clock.md) contributes the horizontal energy argument
  from a different array. We reuse its method, with no WhaleSonic recordings.
* [T-4890](https://github.com/DenisSergeevitch/whales2human/pull/4890)
  introduced the rotated-time improvement and identified the conflicting peak.
  [#4935](https://github.com/DenisSergeevitch/whales2human/pull/4935) asks
  what three base microphones can support. Our primary fits retain all four.
  [Full comparison and provenance](../../experiments/two-parallaxes/README.md#credit-and-overlap).
* UNH, JASCO Applied Sciences, ADEON and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
  via [S4535](../../SOURCES.md#s4535-two-station-timing). Codex performed the
  derivation, implementation, separate computations, checks and writing.
