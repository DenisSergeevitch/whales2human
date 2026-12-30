# T-4687 · The earlier drift did not predict which side carried the next clicks

29 December 2026 · @raphaelorlev with OpenAI Codex · [#4687](https://github.com/DenisSergeevitch/whales2human/pull/4687) · [Plan before splitting directions](https://github.com/raphaelorlev/whales2human/blob/c2d7b27c442a5664dc6cb58140eca8683a2710a9/experiments/side-of-gap/plan.md) · [Reproduce](../../experiments/side-of-gap/README.md)

**Listening farther around a hunting train removed 33 apparent gaps in the coda study.** Ten disappeared only on the side predicted from earlier movement, nine only on the other side, and 14 disappeared either way. An earlier drift of the direction by itself gave no reliable way to choose between those sides.

A fixed listening cone can lose [a moving source](../../experiments/moving-aperture/README.md) or admit [a neighbour](../current/late-track.md). [T-3881](../current/ten-second-tail.md) found a tie when comparing moving and fixed sectors on twelve hidden continuations. In [T-4683](https://github.com/DenisSergeevitch/whales2human/pull/4683) timing located pulses outside the earlier sector. We asked a narrower question. Can we predict **the side**, without trying to guess the exact speed of a whale?

## First test the rule on the two recorders

We fitted the trend of the last 15 seconds of click directions at recorder 705. A line perpendicular to that trend splits the ring from 3° to 10° into two equal halves. We froze the split before testing later clicks. There were 223 previously linked directions in the 522-minute instrument panel of [T-4679](https://github.com/DenisSergeevitch/whales2human/pull/4679). This panel omits all files with retained coda rows in T-3198. It includes overlapping dates and other sounds.

Recorder 384 supplied 3,900 predictions using the earlier time offset. We checked for a single match within 15 ms on 705, testing uniqueness both ways **before using the later 705 angle**. There were 514 missing and 529 ambiguous times. Of the remaining marks, 2,138 were in the original cone, 188 outside the wider cone and **531 in the ring**, from 150 links on 11 dates.

![Six dates have a positive forward score and five have a negative score. On the separate coda recordings, the 33 lost gaps split 10, 9 and 14.](../../experiments/side-of-gap/sides.png)

### Why 288 ahead and 243 behind gave a failed forecast

Pooling marks gives 45 more ahead in 3,900 predictions, or +1.15 per 100. Averaging the signed fraction within each link first gives +0.76. The [plan](../../experiments/side-of-gap/plan.md) also gives each date equal weight. The resulting score is **−2.29 per 100**, versus +0.28 for the best control. For example, 2 November contributed 1,047 predictions, 88 ahead and 58 behind. On 10 November there were just 28 predictions and all seven ring matches were behind. A few observations matter more under equal date weights.

The planned advantage was at least +2.00. We measured **−2.57** with a descriptive 95% date-resampling range of −7.83 to +1.72. Every single date omission gave a negative advantage (−3.72 to −0.92), as did every file-pair omission (−3.93 to −1.16). The sign does not establish a reverse rule. Recordings on nearby dates may share animals.

[The checks](../../experiments/side-of-gap/link-results.txt) gave −3.18 taking the first linked minute per pair, −4.65 excluding files in the earlier waveform check, and −1.59 retaining labelled echoes. On the crowded subset the original link did better than a simultaneous alternative (+2.02 vs +0.48 on 89 directions). The perpendicular comparison gave an advantage of −0.71. None replaces the primary comparison.

## What happens at the calls?

This separate descriptive check reuses [T-3198](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/scored/aside.txt) by @sergey-nechaev and @lemonleks. We rebuilt all 402 original listening directions and all 999 moves. Keep the core throughout. After the call begins, also admit the forward half, the backward half or the full extra ring. Count a break when a gap of at least four seconds and three regular intervals starts no later than four seconds after the coda ends.

| What is admitted after onset | Gap flags | Difference from shifted times, points |
| --- | ---: | ---: |
| Core only | 72 | +1.22 |
| Core and forward half | 48 | +0.33 |
| Core and backward half | 49 | −0.13 |
| Core and full ring | 39 | +0.28 |

The full ring removed 33 flags and added none. All 33 already disappeared with at least one half on its own. On the 14 where either half sufficed, that is two alternative ways to erase the same flag. We cannot tell which marks belong to the earlier source.

The signed measure counts one for a core gap filled by the forward half alone and minus one for the reverse. At the calls that is (10−9)/402. Against shifted calls the difference is **−0.46 percentage points** [−2.90, +1.98], two-sided rank 665/1,000. Excluding T-1545's held files gives +0.95 [−2.21, +4.12] on 294 directions. The signed comparison does not decide whether a call triggered a movement. [Every case](../../experiments/side-of-gap/call-flags.csv) · [Shift details](../../experiments/side-of-gap/calls-result.txt).

Retire this prediction on the current recordings. Movement can curve, a quiet train can drop below detection, and a timing match can be a different acoustic path. The two-receiver check and the coda comparison do not identify individuals or demonstrate that an animal heard a call. The [listener question](../current/listener-summary.md) needs a verified trajectory independent of the clicks used to infer it.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by the University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI. T-2986 by @lemonleks with array methods by @abarsegov. Earlier paired-instrument analyses by @eugeneasib. This reuses data and retrospective detection and echo screens. No biological replication.
