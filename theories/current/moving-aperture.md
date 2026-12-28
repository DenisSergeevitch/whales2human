# T-3823 · A moving source leaves a fixed listening direction

27 December 2026 · @raphaelorlev with OpenAI Codex · [#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823) · [Plan](../../experiments/moving-aperture/plan.md) · [Replay](../../experiments/moving-aperture/README.md)

**Can a source be heard throughout a gap?** Yes, even at unchanged level. A recorder receives 360 clicks from a source moving in a straight line. The longest time between clicks is 0.499894 seconds. Listen within 3° of the earlier direction and there is a gap of over 13 seconds. The same rule finds no gap at any of three earlier checks. Nothing happened at the reference time.

[#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) already calls this silence in a direction. [T-2256](../failed/coda-hush.md) and [T-3099](../failed/coda-listeners.md) explain why we need care assigning a silence to a whale. Here even the recorder need never lose the beam. This is a check on a single measurement. We did not inspect the event list, run the field score or change the planned comparison.

## Follow one crossing

The source emits twice a second and moves 2.5 m each second. Its closest approach is still ahead at the reference time, when it is 450 m away. The rate at which the line of sight changes increases as the source gets nearer. Arrival times include the change in sound travel time. We impose a constant 16 dB above background to isolate direction. This is a test input, with no model of beam strength, propagation loss or how an animal swims.

At each row the detector chooses a direction using only clicks in the previous 15 seconds. For a row one second long it flags a gap of at least four seconds starting by five seconds after row start, given this pace. Each look finds exactly one eligible train. The first row below is the one being tested.

| Row start (s) | Earlier centre | Last click inside relative to start (s) | Long gap starts in time | Clicks for level, before / after | Level change |
| ---: | ---: | ---: | :---: | ---: | ---: |
| 120 | −1.863° | +4.246 | yes | 20 / 5 | 0 dB |
| 103 | −5.748° | +5.762 | no | 20 / 8 | 0 dB |
| 87 | −9.011° | +7.278 | no | 20 / 11 | 0 dB |
| 71 | −11.932° | +8.794 | no | 20 / 14 | 0 dB |

In all four windows the train ultimately leaves the cone. Only the first gap starts early enough. At 120 s there are 13.754 s left to observe after the last click inside. Keep every time and level and set directions to 0°. All four trains still qualify and all four flags are off. Across the [specified grid](../../experiments/moving-aperture/toy.txt) of 401 distances and five phases, 279 of 2,005 paths give just the central flag. The stationary comparison gives none. This fraction describes the chosen paths. It does not estimate the frequency at sea.

**Direction and range matter.** Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3823#issuecomment-8122953396), we reversed only the radial component of velocity. All 279 central-only cases on the approaching paths lie at R = 428–484 m. Beyond 484 m no approaching path in this grid flags at the centre. For receding paths 1,570 of 2,005 meet the train rule at all four looks. None flags only at the centre. In 595 at least one earlier look flags while the centre does not.

Among paths with all four looks, the central flag rate minus the average of the earlier three is **+29.66 percentage points** on approach and **−26.82** on recession. Giving the directions equal weight gives +1.42 points. Pooling all eligible paths instead gives +4.86, because fewer receding paths qualify. See the [post-score recount](../../experiments/moving-aperture/reverse.txt). Neither mix estimates what passes the screen at real calls. The crossing is possible. Its sign in an aggregate comparison depends on timing, trajectory and selection.

## How often does the direction screen make a difference elsewhere?

We used neutral clock times, no caller and ten **other** [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) deployments. For each eligible train, keep the same direction, pace and pre-row clicks. Change only which later clicks of the same assigned track can enter. See the [screen, examples and counts by deployment](../../experiments/moving-aperture/tracks.txt).

| After row start | Gaps / 4,323 | Share | Fixed gaps removed | New gaps |
| --- | ---: | ---: | ---: | ---: |
| Fixed 3° cone | 701 | 16.22% | — | — |
| All directions of that track | 645 | 14.92% | 56 | 0 |
| Move the 3° cone by linear extrapolation | 772 | 17.86% | 29 | 100 |

The fixed screen adds 1.30 percentage points compared with all directions of that track. The central 95% range from resampling 83 UTC weeks is 0.97 to 1.64 points. Deleting one deployment at a time gives 0.95 to 1.42 points. For instance at CHB2019-706 on 18 February 2020, file 13:56:34 UTC, track 0, second 330, the fixed gap vanishes with all directions. At CHB2018-507 on 10 September 2019, file 23:19:13 UTC, track 0, second 180, a moving cone introduces a gap that neither of the other rules finds.

**None of the 56 removals shows the specified steady continuation.** In all, 207 windows have clicks reaching the end within two usual intervals and every intervening gap within a quarter of the earlier pace. None of those 207 flags under the fixed rule. We have no field example here that passes the strict steady-train test of the mechanism above. Simply extrapolating direction introduces more gaps than it removes.

The [T-2986 assignments](../../tools/whale-minutes.md) use later sound. A track can end, swap source, contain another animal, lose clicks or change its own pace. Even the all-direction count omits unassigned clicks. The comparison samples different places and times and does not measure the difference between real and shifted codas. An effect shared equally by both times could cancel. **Do not subtract 1.30 points from any coda result.**

**Source sensitivity, after scoring.** Removing 19 Virginia Canyons days flagged by [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) left 4,298 windows, with 698 gaps at a fixed direction and 645 with all later marks on the track. The difference fell from 1.30 to 1.23 percentage points. The broader file exclusion inspired by [#3681](https://github.com/DenisSergeevitch/whales2human/pull/3681) gave 1.24. No regularly continuing train met the fixed-gap test under either cut. These [two exclusion checks](https://github.com/raphaelorlev/whales2human/blob/415aee59c8d246ed806ad3798ac189e9d432615d/experiments/redraw-tracks/README.md#virginia-canyons-label-sensitivity) use the same catalogue and do not establish which species made a sound.

## What would settle a case?

Use an independent position track and a second recording with documented coverage to follow the same source through the gap. Predict its arrival time and direction on each recorder using its path and propagation delay. Ask whether the missing beats move to the predicted side and persist at the predicted cadence, with matched earlier times and wrong-side directions as controls. Losing the source on both recorders leaves the case open.
