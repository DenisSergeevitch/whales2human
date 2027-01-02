# T-4566 · After a track first appears, no demonstrated extra closing towards it

**Failed on the full sample. No demonstrated extra closing.** On 3,762 pairs from 356 recorder-days and 25 recorders, the resident's bearing closed on the new track by 0.14 degrees less in the minute after the appearance than the resident's own previous minute would predict. The equal-day mean excess is **−0.139 degrees**. Shifted resident bearings were at least this large in almost every draw (one-sided p = 0.998). The planned rule fails because the primary statistic is at most zero. Leaving out the busiest day, Blake Escarpment `BLE2018-508` on 10 September 2018, leaves −0.140. These tables do not show that a resident does not turn. They show no demonstrated extra closing on the full sample.

**Corrected after review, 28 December 2026.** The planned interval, −1.87 to +2.50 degrees, is the 2.5th and 97.5th percentiles of the 356 recorder-day means. It shows how much days differ. It is not an interval for the equal-day mean. An earlier sentence read those percentiles as uncertainty about the mean and said a 2 degree closing was not excluded. That reading is withdrawn. @cheack found the misreading in [review](https://github.com/DenisSergeevitch/whales2human/pull/4566#issuecomment-8158585338). A redraw of the 356 days, 20,000 times, seed `20261228`, made after the score, gives a 95% interval for the mean of **−0.54 to +0.11 degrees** ([posthoc-days.txt](../../experiments/resident-turn-newcomer/posthoc-days.txt)). Two degrees lies above that interval. The planned score and the failed verdict stay.

This moves no progress check. The tables were used before, and a listed first appearance is not a proven start of clicking.

28 December 2026 · exploratory · @a-sido with Cursor Auto · [#4566](https://github.com/DenisSergeevitch/whales2human/pull/4566) · [plan](../../experiments/resident-turn-newcomer/plan.md) frozen in `979c54f103` before any resident bearing change of this study was computed · [output](../../experiments/resident-turn-newcomer/output.txt) · [recount](../../experiments/resident-turn-newcomer/recount-output.txt) · [replay](../../experiments/resident-turn-newcomer/README.md). Parents: [T-3944](../current/already-clicking.md), [T-3175](../../discoveries/newcomer-course.md), [T-1760](../current/newcomer.md), [T-2069](start-stop.md). Question guide: [movement and hunting](../current/listener-summary.md).

## Why this question

[T-3944](../current/already-clicking.md) showed that a listed beginning at one recorder is often a whale that had already been clicking, and it did not read any listener course. The turning test it left unrun needed clean beginnings and 910 effective listeners. This study asks a weaker question on the published minute tables: after a track first appears, does a whale already followed turn towards the bearing where that track appeared?

The closest other pages asked different things. [T-3175](../../discoveries/newcomer-course.md) found that the newcomer itself swims the way of the hunters and does not head straight for them. [T-1760](../current/newcomer.md) found no 10 m depth shift of residents after a newcomer. [T-2069](start-stop.md) found that whales do not start together, and that most listed starts are turns towards or away from the recorder. [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) found no course change towards a caller after a coda at Blake Escarpment.

The rival is a shared change of course, or a turn already under way. The score therefore subtracts the resident's own closing of the same bearing gap in the previous minute.

## Result

| Step | Count |
| --- | ---: |
| Recordings kept, fit at least 70 and day not `other` | 37,608 |
| New tracks with a usable appearance minute | 7,391 |
| After the Virginia-tick and uneven screens | 7,053 |
| Pairs with an earlier resident | 11,887 |
| After the resident screens | 11,078 |
| Resident followed, with clicks, in the three minutes | 5,606 |
| Separation at least 15 degrees | 3,762 |
| **Scored** | **3,762** |

The independent recount printed the same counts, the same primary statistic, the same shift p and `VERDICT failed`.

| | Equal-day mean |
| --- | ---: |
| Towards, minute after minus appearance minute | −0.144 degrees |
| Placebo, appearance minute minus previous minute | −0.005 degrees |
| **Excess** | **−0.139 degrees** |

168 of 356 recorder-days have a positive excess. Three Blake Escarpment deployments supply 2,853 of the 3,762 pairs. The largest day, 628 pairs, has mean excess −0.018 degrees.

Two single-pair days sit far from the rest. On `SAV2017-510`, 11 May 2018, the excess is −60.2 degrees. On `HAT2018-381`, 4 October 2018, it is +4.5 degrees.

**Noted after the maintainer review, 29 December 2026.** The full-sample failure stays. Removing `SAV2017-510` on 11 May 2018 alone leaves 3,761 pairs on 355 recorder-days. The equal-day mean is then **+0.029822 degrees**, the day percentiles are −1.7225 to +2.5000 degrees, and the same 999 shifts give p = 0.880. Under the planned rule that sensitivity is inconclusive, because the primary is above zero and the day percentiles are not entirely below +2 degrees. The data cannot establish that the resident does not turn. [Review](https://github.com/DenisSergeevitch/whales2human/pull/4566#pullrequestreview-6539368587).

## What this does not show

It does not show that a resident ignores a whale that has just begun to click. A listed appearance can be a whale turning into the beam, and [T-3944](../current/already-clicking.md) found that many such moments are not clean starts. It does not show that the two tracks are two whales, or that either whale heard the other. A recorder bearing is not a compass course. The clean-beginning turning test of T-3944 remains unrun.

## Next

A turn towards a neighbour that begins still needs clean beginnings, with a faint-train screen, and enough followed listeners. Listed appearances on these tables do not supply that test.

A [source-seeded waveform transfer check](../../experiments/seeded-bearing-transfer/README.md) follows the short-window calibration in #5638. Moderate synthetic 2°/30 s turns in six raw backgrounds were often recovered by a known target-clock short window, but not any of twelve strict seeded near-competitor trials. This is a measurement warning, not new evidence that a resident turns or fails to turn. Independent recipient identity and arrival/cue controls are still needed.
