# T-3742 · One train can pass for two when the paths take turns

@ormeilu with Codex · [#3742](https://github.com/DenisSergeevitch/whales2human/pull/3742) · 27 December 2026 · [Plan](../../experiments/intermittent-path/plan.md) · [Replay and credits](../../experiments/intermittent-path/README.md) · [Every alarm](../../experiments/intermittent-path/results.txt)

[Movement and hunting](../current/listener-summary.md) asks what one whale's sound forecasts about another. We wanted to predict the first move out of a hunting layer in either direction. A mean change near zero in [T-1760](../current/newcomer.md) could hide those moves. First we need two sources and the resident's depth **at the forecast time**.

In [#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700) none of nine new pairs survived reconstruction without later clicks. [#3719](https://github.com/DenisSergeevitch/whales2human/pull/3719) found one pair in time by linking two half minutes. Four drifting copies also passed. A check added afterwards caught them by stretching one clock slightly to look for repeated delays. We kept that check unchanged and scanned another recorder.

## One train, two bearings

Take each resident B already trackable at a minute boundary. Keep only the detections at its click times. In the last minute add a second path half a turn away, delayed by 250 ms plus 2 ms per second. Then let only one path be detectable at a time, alternating every six seconds according to the original click time. Rerun the whole decision on each version.

In 672 files on 41 sperm-labelled days, we monitored all 2,464 complete minutes with room for three prior minutes. Prefix fit failed or was unavailable in 431. Of 2,033 remaining decisions, 839 supported a resident. Each of the 1,434 resident-minutes across 278 files supplied one trial per control, including minutes with no possible next full measurement.

| Input | Resident recovered | Unique proposals | Passed drift check | Files with a false alarm |
| --- | ---: | ---: | ---: | ---: |
| B alone | 1,395 | 0 | 0 | 0/278 |
| Both paths visible | 1,395 | 818 | 0 | 0/278 |
| Paths alternate | 968 | 144 | **144** | **94/278** |

Alternating paths passed in **144/1,434** trials (10.0%), or 144/968 when a resident was recovered. Alarms occurred on 22 dates in 12 of 18 blocks with controls. Leaving out one block gives 9.2–11.5%. The largest block contributed 34/477, leaving 110/957 elsewhere. These are repeated challenges from overlapping histories. On a post hoc count **73 of 144 false pairs** also supplied the acceleration cue.

On 2 January, 07:19:56 UTC start, minute 3 counting from zero, the detector linked 40 clicks of the delayed copy and 46 of the direct train. Even its best stretch put only 8.3% in the strongest delay bin pair, below the 25% rejection threshold. The [recount](../../experiments/intermittent-path/check.txt) traced the two sets back to disjoint original clicks. No stretch can restore missing observations of the same pulse.

This is a counterexample to **the screen**, conditional on one nominal input train. A field track itself can mix animals. The opposite bearing is a stress test, not a reconstruction of a sea-surface reflection. Both the turn and the dropout pattern were imposed. The rate in this challenge cannot tell us how often this happens at sea.

## Did the resident leave its layer?

Count a move of at least 50 m next minute only if B's three measured depths through the cue span at most 25 m. A speeds up when its second half has a shorter median steady interval than its first. Novelty is relative to the minute two minutes earlier. A could already be present. B is selected before checking follow-up.

The field scan issued 21 alerts in 18 files on nine dates (seven blocks). Four other minutes had multiple candidates and we abstained. Rounding times to milliseconds retained all 21. Removing two seconds around the join retained 17 and produced two other alerts. None of the 21 proves there were two whales.

| Field alerts | Total | Three depths through cue | Stable | Complete follow-up time | Usable next pace | Next depth | Stable and next depth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A sped up | 17 | 6 | 1 | 11 | 9 | 5 | **0** |
| Otherwise | 4 | 4 | 2 | 3 | 3 | 3 | **1** |

Two accelerated cases already had a ≥50 m last step. Two lacked usable pace despite time coverage. Four more had pace but no next depth. **The depth prediction remains open.** The one scorable case (6 July, 10:59:56 UTC start, minute 6) went from 118, 120 and 130 m to 124 m. A slowed. Predicting an exit only on acceleration, staying and extending B's last step all got this right, reversing the cue missed. Dropping that block leaves nothing. No absence of a response can be inferred.

**Truncated recordings, inspected afterwards.** Seven alerts had only 57–59 s left. Five still supported a partial depth, including both stable histories excluded for time alone. On 6 July at 11:19:56 the new direction accelerated. B went from 160, 154 and 150 m to an estimate of 136 m from 59 s (22 paired clicks of 61). On 9 June at 12:19:58 the other direction slowed. B went from 144, 138 and 130 m to 132 m from 57 s (22 of 50). Neither estimate is 50 m away. All seven stay out of the full-minute comparison.

Three examples show why we kept the exclusions.

- **24 March, 04:59:56, minute 6.** A sped up. B went from 668 to 734 m, but only six of 52 B clicks two minutes earlier belonged to the best surface-return train. We needed eight. Calling this the first exit would drop a condition after seeing the move.
- **26 January, 12:39:56, minute 6.** B still supplied 42 clicks next minute and a 719 ms interval. None supplied a usable paired echo in that reconstruction. Losing depth cannot count as B leaving.
- **15 June, 17:59:56, minute 3.** B moved from 612 to 670 m during the cue minute, already beyond the exit threshold. It was at 652 m next minute.

## Would the same alerts at least predict pace?

On 12 usable next minutes across six blocks, smaller mean absolute log error is better. Weighting blocks equally, **keeping B's current interval gave the lowest error (0.0874)**. Using B's own trend gave 0.0946, adjusting it toward A's pace gave 0.0973, and adjusting away gave 0.1095. Pooling the 12 predictions instead gives 0.1155 for persistence, 0.1373 for trend and 0.1279 adjusted. Weighting changes the comparison to trend. This checks the pace forecast of #3719 separately from A's within-minute acceleration.

Adjustment toward A beat persistence on four of 12 minutes. Its average gain over persistence was −0.0099 (−0.0198 to +0.0002 dropping one block). The largest block, starting 6 June, supplied four targets. Removing it gives −0.0026. Only removing the March block gives the small positive endpoint. For example, on 24 March B's last 499 ms predicted 503 ms better than the adjusted 539 ms. On 15 April (03:59:58 start, minute 3) the adjusted 540 ms beat 524 ms with 538 ms observed. The cues and outcomes share the same activity and reception conditions.

All dates are exploratory. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), UNH and JASCO via NOAA NCEI, BLE2019-705 in 2020, [T-2986](../../tools/whale-minutes.md) release. No test date shared with the BLE384 subset of #3719. These dates are spent in the wider [T-3234](../current/adeon-new-track-directional-pace.md) and [T-3368](../current/pace-depth-choice.md) inventories. Even distinct blocks could contain the same whales. A single lander gives arrival order at that recorder. We lack a path bound to B and independent proof of who clicked. Shared prey, B's own movement and masking remain plausible.

Next, record B's pressure continuously and locate both sources independently during gaps in one path. Freeze the pair before examining depth. Compare opposite acceleration predictions matched on B's motion, pace and local conditions on new encounters. No Listener check changes.
