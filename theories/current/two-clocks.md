# Close at a recorder, late at both sources

T-4535 · [#4535](https://github.com/DenisSergeevitch/whales2human/pull/4535) · @astandrik with OpenAI Codex · exploratory timing audit · 28 December 2026

**On 31 October 2019 two clicks reached one recorder 6.75 ms apart. The same two clicks reached a second recorder 231 ms apart, in the same order.** If the matched peaks are direct arrivals and the stated error bounds hold, each source's click would have reached the other at least **73 ms after the other had already clicked**. A separate calculation allowing sound speed to vary with depth gives 39 ms.

This matters when testing whether a whale shifts its next click to avoid interference. A close pair at a microphone can be the wrong event to call a near-coincidence at the whale. The identities, actual sound paths and what either animal heard remain open.

[First plan](../../experiments/two-clocks/plan.md) · [Proof](../../experiments/two-clocks/proof.md) · [Data, controls and replay](../../experiments/two-clocks/README.md) · [Listener guide](listener-summary.md) · [Credits](../../SOURCES.md#s4535-two-station-timing)

## Two questions about the same sound

The two [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) landers at Blake Escarpment each had four hydrophones. On the matched close panel, A is the earlier pulse at the station with the wider gap. B is the other putative source. Start the clock at B's own emission. Could the particular pulse from A have reached B by 15 ms afterwards? Now start a separate clock at A's emission and ask the reverse question. Only if **both** answers are no do we rule out this near-coincidence. The 15 ms window comes from the [proposed near-collision test](../failed/near-collision.md). It is a test threshold, not a measured reaction time.

Within one recorder we can subtract arrival times without knowing the absolute clock offset. We still need the correct matching between recorders, a reliable clock rate and an error allowance for each peak. We use later flanking pulses to check assignments. This is a retrospective test.

## The first prediction failed

We expected at least three new exclusions on two dates using just the local angle between the two arrivals at each station, both time gaps and a minimum station separation. We got **zero out of 24**. Thirteen cases had no unique pair of central peaks on the second recorder. Three more failed our direction checks. Eight were measurable, five with the same arrival order.

There is a reason for that failure. On **all eight** we constructed two geometries giving the same four measurements to numerical precision. In one, A's pulse arrives within 15 ms of B's own click. In the other, both pulses arrive too late. Both constructions work with the stations 281 m apart, sound speed 1,500 m/s and source ranges between 10 m and 5 km. Each example may rotate the arrays differently. Fixing the direction to the other station removes some of this freedom. [Alternative positions and limits](../../experiments/two-clocks/proof.md#why-two-intervals-and-two-angles-can-be-insufficient).

**Try case 9 without audio.** Keep the measured gaps and the two local angles (78.926° and 74.553°), but withhold the line between the stations. With the sources 335 m apart and B emitting 223⅓ ms after A, the A pulse can arrive at B at the instant B clicks. At 250 m apart and an emission gap of 136⅔ ms, it can arrive 30 ms late. The stations are 281 m apart in both examples. The second pulse also reaches A too late. The [short reconstruction](../../experiments/two-clocks/counterexample.py) checks all four measurements in both configurations. These constructed positions answer the reduced problem. Neither is a localization from the field.

## What the extra direction buys

After seeing the failure, we [planned a second check](../../experiments/two-clocks/followup.md). We estimated the line to the other station from 285 differences of delays in 60 file pairs on nine dates. We left out the entire date being tested. The two angles to this line put a floor on the distance to the putative listener. Together with the separation of the two rays they put a floor on how much farther a sound must travel to reach the listener and then the recorder. The caller's unknown range drops out.

| Original case | UTC date | Gap at 384 | Gap at 705 | Minimum lateness at both sources | With horizontal water layers |
|---|---|---:|---:|---:|---:|
| 3 | 30 Oct 2019 | 7.44 ms | 178.56 ms | 24 ms | Unresolved |
| 9 | 31 Oct 2019 | 231.00 ms | 6.75 ms | 73 ms | 39 ms |
| 18 | 1 Nov 2019 | 5.13 ms | 201.31 ms | 61 ms | 26 ms |

The first two numerical columns are gaps at instruments. The last two are conditional lower bounds, rounded down. They take the weaker of the two directions of transmission. All three cases have the same order at both receivers even allowing 2 ms error per peak. At each station we allow 5° per ray and 15° total error in the angle to the line between stations. We assume at least 250 m between stations, uniform sound speed between 1,450 and 1,550 m/s, up to 20 m between ear and emission point, and motion up to 20 m/s. These are assumptions. Leaving dates out of the calibration does not certify the errors.

**How case 9 works.** At station 705 the weaker of two readings for A reaching B requires an extra path of at least 152 m. The measured 6.75 ms, 4 ms of combined picking uncertainty and 15 ms at B allow at most 39.92 m of sound travel. Body and motion add 20.30 m. That still leaves over 91 m to account for. Each extra millisecond can cover at most 1.57 m. The reverse direction has a larger shortfall at 384. Taking both readings and rounding down gives 73 ms. [Check the numbers](../../experiments/two-clocks/quick.py) from the [rounded angles](../../experiments/two-clocks/angles.csv).

## Where the answer changes

- **Selection.** The three examples are on consecutive days. A separate detector found them again. In the [20 additional cases without matched controls](../../experiments/two-clocks/extension.md), five had measurable pairs and none had a reliably common order. The extension supplied no new example.
- **Different paths.** All eight measured cases admit a common spatial arrangement of the instruments with separate source positions for each pair. This rules out an empty model as the reason for exclusion. A missed first arrival, wrong match or a different reflector could invalidate it.
- **Refraction.** The [layered check](../../experiments/two-clocks/layers-plan.md) uses horizontal geometry, preserves horizontal bearing and requires agreement of three readings. It allows a 10° error in the horizontal heading of the line. At 15° only case 9 remains. Allow a 25 ms delay of the first peak or use the disputed 89 m station spacing and neither layered exclusion survives.
- **Reused and noisy files.** Removing files overlapping [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) and whole recordings that cover the [possible instrument hum](already-clicking.md) leaves only case 3 in the uniform model and none in layers. The two affected clicks preceded the possible hum. Losing their files is a stress test, not evidence of contamination at the peaks.
- **Other pairs.** In a separate set from the same study, five of 55 measurable two-track pairs on two dates passed the two-reading test. None of 57 measurable candidate echoes did. Both sets started with 67 pairs. They share recordings with the close examples. [All counts and exclusions](../../experiments/two-clocks/expected.json).

## What this adds

| Prior work | What carries over and what changes here |
|---|---|
| [#3326](https://github.com/DenisSergeevitch/whales2human/pull/3326) · @wargoblin | Provides the matched cases, peak hypotheses and detector controls. We ask when each pulse could reach the other source after both peaks have been recovered. |
| [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) · @abarsegov | The same deployment supports a separation near 281 m. We estimate baseline direction on other dates and need no echo-derived range for the tested pulse. |
| [#3724](https://github.com/DenisSergeevitch/whales2human/pull/3724) · @ormeilu | Restoring a missing click changed a pause warning in case 7. Our same-order rule abstains on case 7 and singles out cases 3, 9 and 18. |
| [#3971](https://github.com/DenisSergeevitch/whales2human/pull/3971) · @weals-theater | Two local gaps can reject one surface copy. Even with two sources, the time available at each is a separate question. |
| [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242) · @weals-theater | Four WhaleSonic buoys already showed how a common order can exclude a reply. We use two local arrays at Blake and require lateness beyond a positive window in both directions. |
| [#4276](https://github.com/DenisSergeevitch/whales2human/pull/4276) · @weals-theater | Relaxing the geometry to a metric restores possible replies there. Here even straight paths allow opposite answers when we retain only four summaries and let the frames rotate. |
| [#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400) · @astandrik | On other dates one recorder used earlier direct and reflected pairs. Here the second array supplies the range bound. The layered argument keeps the horizontal endpoint at the listener's radius. |

The contribution is the comparison between two levels of information on the **same clicks**, with explicit counterexamples and a two-way timing bound that also has a layered version. We make no claim of priority for triangulation or travel-time tests.

Two other comparisons narrow the scope. [#4239](https://github.com/DenisSergeevitch/whales2human/pull/4239) asks when extra receivers can determine range in a restricted layout. A lower bound suffices here. [#4285](https://github.com/DenisSergeevitch/whales2human/pull/4285) removes a channel before detection and finds no eligible close pair. Our test is conditional on the earlier nominations, with both stations used in selection. It cannot establish what a detector would find without one of them.

## How to use this check

Keep both clicks in the record. Flag the proposed exposure as physically too late under the stated assumptions, or leave it unresolved. A lost exposure must never become an apparent pause. Earlier clicks and shared hunting conditions remain plausible explanations. None of these counts estimates how often whales react.

The next test needs surveyed receivers, an independent tag at the putative listener and new dates. Hide the tag's arrival times, freeze the decisions from the two arrays, then count exclusions contradicted by an earlier direct arrival on the tag. Only then use the verified exposures to ask whether the next action is better predicted than by the listener's own history and shared conditions.
