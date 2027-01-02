# The pulses that seem too late have weaker support on the other microphones

T-4581 · [#4581](https://github.com/DenisSergeevitch/whales2human/pull/4581) · 28 December 2026 · @astandrik with OpenAI Codex · exploratory audit

[Shared rhythm](shared-rhythm.md#key-search) · [Listener guide](listener-summary.md) · [Source ledger](../../SOURCES.md#s4581-four-buoy-timing-and-sensor-checks)

[First plan](../../experiments/layered-clock/plan.md) · [Derivation](../../experiments/layered-clock/proof.md) · [Data and prior work](../../experiments/layered-clock/sources.md) · [Replay](../../experiments/layered-clock/README.md)

Each of four buoys carried four microphones. The original detector used the top one on each buoy. **The other microphones supported all eight proposed arrivals in 8 of 47 pairs (17%) where straight paths ruled out a reply, compared with 46 of 111 other pairs (41%).** The shortfall appeared on all three dates with both groups. We had predicted comparable coverage.

Allowing sound speed to change with depth retained 44 of the 47 timing exclusions. Seven of those 44 passed the eight-mark test. Of the seven, five agreed with one reconstruction on at least two local angles, one contradicted the assumed geometry even with competing lag peaks and one had only a single usable angle comparison.

This is a check on proposed acoustic exposures. It uses both pulses after the event. It does not establish how many animals were present, which signals were heard or whether another whale's next action is predictable.

## Why four clocks can disagree with a possible reply

Suppose one click arrives first at all four buoys. Could the other click have been a reply? At a fixed receiver in the first-arrival model the proposed cue must arrive no later than the proposed reply. Sound from the first emission must also have time to reach the second source. If the detour through that source costs more time than the measured gap allows at even one buoy, the proposed reply fails.

[The four-buoy study, T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242), by @weals-theater, found 47 such cases using direct sound. In [T-4276](https://github.com/DenisSergeevitch/whales2human/pull/4276) the same 47 allowed a 10 ms response in an abstract distance network. Both results can hold. The network need not be realizable in water. Our question is how much direction information survives when the paths can bend and we do not choose a sound-speed profile.

We allow any static isotropic horizontal layers with speed between 1450 and 1500 m/s. The proof needs fastest arrivals and space for the altered paths. Currents, horizontal gradients, obstructing topography or selecting a later reflection can break the argument. The five available casts in seven files span 1467.379 to 1477.853 m/s. Two files have no cast. These measurements do not bound every path.

The new step is to minimize the horizontal contribution to travel energy while holding a path's sequence of depths fixed. This does two jobs. It bounds how squared travel time changes when the horizontal endpoint moves. It also bounds the cost of forcing a path through the other source. Combining the two inequalities yields a test without a fitted depth or maximum range. [The proof](../../experiments/layered-clock/proof.md) states the physical assumptions separately from the [algebra checked in Lean](../../experiments/layered-clock/ByLayer.lean).

## What we add to the earlier tests

| Earlier work | What this study tests separately |
|---|---|
| [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242) · @weals-theater | Keep the original matches and groups. Allow unknown horizontal layers and check the same arrivals on the side microphones. |
| [#4276](https://github.com/DenisSergeevitch/whales2human/pull/4276) · @weals-theater | An abstract distance network can permit a response. We ask which constraints return when paths must share a depth-dependent propagation law. The receiver distances and error budgets differ between studies. |
| [#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400) · @astandrik | Earlier direct and reflected pulses on one recorder constrained range at Blake. The four-buoy method needs no earlier echo assignment. |
| [#4535](https://github.com/DenisSergeevitch/whales2human/pull/4535) · @astandrik | Two arrays at Blake used measured angles and a calibrated baseline. Here four synchronized clocks supply the initial test before we extract local angles in Norway. |
| [#3142](https://github.com/DenisSergeevitch/whales2human/pull/3142) · @ERuban | Reproduce the November key discrepancy. Use voltage records to challenge the timing test itself, then test a peak-selection change on other dates. |

The contribution is an explicit time bound without a chosen speed profile, paired with a check of **which proposed events survive on sensors omitted from the detector**. We claim no priority for order tests or underwater localization. All scores were known when this PR opened. [The plan history](../../experiments/layered-clock/README.md#reading-the-attempts-in-order) separates the original predictions from follow-ups.

## What can be excluded on the existing nominations?

We repeated the published selection and the earlier calculations. [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140) recorded the same sounds on multiple hydrophones. [T-1469](s09-3of4-pace.md) nominated the pulses. [T-4006](../../experiments/buoy-pairs/plan.md) paired them by segment and reference buoy, allowing different tracks. As [the author clarified](https://github.com/DenisSergeevitch/whales2human/pull/4242#issuecomment-8137238963), only 3 of 336 pairs were within a track and none of those entered the 47. Of 336 proposed pairs on six dates, 267 had explicit fits to two emissions. In 158 of those fits the order was the same on every receiver even with the parent timing allowances. The 47 direct exclusions are the fixed primary panel. We assumed the original association, 2 m of residual position error on top of measured displacement and rounding, 1 ms peak picking and 1 µs clock uncertainty per mark. A fit need only be possible in the allowed class.

| Separate change to the baseline | Parent cases still excluded out of 47 |
|---|---:|
| Unknown horizontal layers, 1450–1500 m/s | 44 |
| Wider speed range, 1400–1550 m/s | 40 |
| 5 m position and 3 ms peak error | 44 |
| Up to 25 ms between the first arrival and the recorded peak | 20 |
| Another 250 ms for a possible earlier cue | 23, all on one date |
| Free local labels and capped surface returns, 2 m and 1 ms | 30 |
| Must survive every single-buoy omission | 2, both on one date |

[Counts and dates](../../experiments/layered-clock/expected/timing.json). The original prediction required exclusions on at least two dates. There were 23, 14, 6 and 1 on four dates, leaving 21 after deleting the largest contributor. A greedy pass without reusing an input row retained 42 of the 44. None of the 48 explicit examples admitting a response lost that direction. Failure to exclude remains unresolved. A different fitted response cannot be inferred for the three lost exclusions.

The surface row retains the primary 2 m and 1 ms budgets. [T-4242's wider test](../../experiments/buoy-order/assignment-plan.md) used 5 m and 3 ms together with free assignments and reflections, leaving 13 of its original 47. The two counts answer different questions.

In the omission test we drop one buoy at a time **after nomination** and require the same pair to pass every omission. [@abarsegov's comparison](https://github.com/DenisSergeevitch/whales2human/pull/4242#issuecomment-8132263052) also considered one suspect channel per file in the earlier model. [#4285](https://github.com/DenisSergeevitch/whales2human/pull/4285) removed a channel before detection. Our side-channel test keeps the four buoys and examines their other microphones.

## The excluded pairs had fewer complete detections

We next looked only at the other three sensors on each buoy, given the times picked on the top sensor. [The frozen rule](../../experiments/layered-clock/wave-plan.md) requires an impulse standing out from nearby sound in two side channels, with local waveform agreement at plausible lags. Every pair needs **eight** detections. On the 47, 277 of 376 individual nominations passed, versus 28 and 18 when shifted by −137 and +137 ms. Eight pairs passed all eight checks. Seven of these were among the 44 layer exclusions. No shifted pair passed on this panel.

That result prompted a [separate comparison](../../experiments/layered-clock/outside-plan.md) on all other 111 common-order pairs, with no shared input row. We predicted no coverage deficit on average and at least a tie on two comparable days. **We were wrong on all three days.**

| Date | Complete among the 47 | Complete among the other 111 | Difference, percentage points |
|---|---:|---:|---:|
| 24 Dec 2023 | 3/25 | 18/50 | −24.0 |
| 29 Dec 2023 | 5/14 | 4/8 | −14.3 |
| 2 Jan 2024 | 0/7 | 22/44 | −50.0 |
| 7 Dec 2023 | — | 0/2 | — |
| 4 Jan 2024 | — | 2/7 | — |
| 11 Jan 2024 | 0/1 | — | — |
| All | 8/47 | 46/111 | −24.4 pooled |

[Full comparison](../../experiments/layered-clock/expected/outside.json). With equal weights on the three shared dates the difference was −29.43 points. Leaving out one day gave −37.0 to −19.14. Without repeated rows it was −28.92. The prediction of no complete shifted pair also failed, once at +137 ms in the other group. Neither shifted pulse had a matching four-receiver row in the original marked table within 1.5 ms. The marked table does not document every sound. The three dates with both groups give only a descriptive comparison. We cannot treat individual clicks as independent trials.

The [anonymous measurements](../../experiments/layered-clock/side-marks.tsv) let readers [recount both groups and both shifts offline](../../experiments/layered-clock/README.md#recount-the-side-microphones-offline). Two side sensors must each reach 3× background and their **own** signed correlation must reach 0.55. A single failed mark breaks the eight-mark requirement. All 1,264 nominations remain in the table, including repeated uses of the same pressure window. Checking these scores cannot tell us which animal produced or heard a pulse.

[After seeing the deficit](../../experiments/layered-clock/selection-plan.md) we compared conditions within five shared recording segments. The equal-day difference was −31.78 points. After also splitting by strength on the original top channel it was −19.29, with almost no difference on two dates. Among 21 disjoint pairs matched by segment, time and gap, the other group alone passed nine times and the excluded group alone twice. Both passed once and neither passed nine times. No local unordered pair of track identifiers appeared in both groups within a segment. We cannot separate an effect of the selection from differences between sources or their visibility. Three days cannot establish a population rate.

## Why a local detection is still insufficient

[The local angle test](../../experiments/layered-clock/direction-plan.md) uses delays on the tetrahedron to compare the directions of the two waves. It does not need an absolute compass reading. It does need known inter-sensor spacing, a reliable local wavefront and limited rotation between marks. These are assumptions. On the 47, 31 had at least one usable local comparison. Four contradicted every screened **direct** fit. Allowing alternative lag peaks and refraction still produced a contradiction on three dates, including one fully detected case. An assignment, path or sensor assumption may be wrong. Among 48 controls with a fitted possible reply, 42 had a usable comparison and none contradicted the model. Our prediction of at least one such contradiction failed.

For the five locally compatible cases the baseline timing test still rejects both directions at 15 ms even allowing 20 m of ear offset and 20 m/s movement. The largest whole-millisecond margins certified by this procedure were 51, 208, 209, 507 and 531 ms. These bounds concern how late each pulse could reach the other source. We did not measure reaction times. The five belong to five track groups on two dates. The timing decision survived replacing the upper microphone's mark times by the median side-channel peak time on all five. Allowing a missed first arrival of up to 25 ms left three. Requiring the timing result to survive any one missing buoy left one. [Simultaneous stresses](../../experiments/layered-clock/expected/intersection.json) matter. Two passed with 5 m position, 3 ms picking, 25 ms late path, body offset and the 15 ms window together. A different two passed the more demanding three-side-pair acoustic gate. No case passed the joint stress for every choice of one omitted buoy.

| Certified margin (ms) | All three side pairs | 25 ms late peak | Every single omission | Combined errors |
|---:|:---:|:---:|:---:|:---:|
| 51 | Yes | No | No | No |
| 208 | Yes | No | No | No |
| 209 | No | Yes | Yes | Yes |
| 507 | No | Yes | No | Yes |
| 531 | No | Yes | No | No |

Each row is one pair. “No” means the particular check did not pass. The margins order the rows and use the primary timing errors with the stated body and motion allowances. A larger margin need not identify a better recording.

## A moving speaker exposed a failure

On [12 January](../../experiments/layered-clock/speaker-plan.md) we checked whether the screen would admit two known parts of a single test signal 30 ms apart. We verified the signal against recorded voltage without using the GPS range to choose a peak. Among 51 scheduled starts, 190 of 204 long-template comparisons passed. There were 46 complete four-buoy short-template cases. The strongest peak left one set internally inconsistent, a failed control. The largest absolute range residual was 33.42 m. Applying 34 m as an error stress at every buoy removes all 47 exclusions. That residual combines location, path, timing and peak choice.

We then [tried the first peak corroborated by two side sensors](../../experiments/layered-clock/front-plan.md). The same 46 cases all remained possible. On the same 190 comparisons, RMS residual fell from 3.605 to 1.786 m. Without the two largest original errors it fell only from 1.951 to 1.793 m. Median absolute error rose from 1.260 to 1.289 m.

**The improvement failed to transfer.** Across the other four dates eligible for [the fixed comparison](../../experiments/layered-clock/transfer-plan.md), 25 of 33 views were in common. The earliest rule had higher RMS on every date, 2.694 versus 2.398 m pooled. Expanding the search from 650 to 2650 ms gave 32 common views with the same direction. The published approximately 2 m RMS calibration cannot be treated as a universal maximum on individual picks.

We used 27 November separately because of its known key problem. As in [T-3142](../../experiments/key-search/README.md), starts 78 and 79 matched keys 80 and 81, and 80 and 81 matched none of 180. [The buoys shared a sound](../../experiments/layered-clock/expected/shared.json) on all four November events. On the last listed entry in each January file we found neither a matching voltage key nor the same cross-buoy support. This comparison passed on 46 of the 48 other January events. The separate sweep control missed its required five successes out of six, achieving four. No conclusion about silence or a numbering error follows for the January entries.

## Practical use

For each proposed link report the timing decision, number of supported marks and any disagreement in direction. [Try an artificial pair](../../experiments/layered-clock/README.md#try-the-rule-offline) before applying the rule. A failed sensor check may mean a weak signal. An open interval does not demonstrate hearing.

Keep the observed actions. Flag the proposed causal link for inspection and keep all unresolved cases in view. Removing a click after rejecting a particular cue would create an artificial pause. Restricting evaluation to strong complete signals also changes who and what is sampled.

The next decisive check needs independently assigned emitters, a synchronized tag close to the receiver and new encounters. Hide the tag arrival and freeze the four-buoy decisions first. Count false exclusions including cases where the model rejects the observations themselves. A behavioral forecast would then have to beat the receiver's prior activity and the shared scene on those encounters. No such improvement has been established here.
