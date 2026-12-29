# T-4578 · After a track first appears, does a whale already followed close the distance to it?

**Inconclusive.** Two counts stay visible. The literal plan, without the extra comparison-whale screens, scores 595 pairs, equal-day excess **+3.79 m**, shift p 0.432. The original implementation, which also applies the Virginia-tick and uneven screens to comparison whales, scores 586 pairs, equal-day excess **+5.88 m**, shift p 0.405. Both readings are inconclusive. One recorder, `BLE2019-705`, went the other way on the implementation count (−25 m).

**Corrected after review, 28 December 2026.** The recorder-day means run from −154 m to +182 m. Those are the 2.5th and 97.5th percentiles of the 37 day means. They show how much days differ. They are not an interval for the equal-day mean. An earlier sentence read that spread as uncertainty about the mean and said a 100 m extra closing was not excluded. That reading is withdrawn. @cheack found the misreading in [review](https://github.com/DenisSergeevitch/whales2human/pull/4578#issuecomment-8162543551). A redraw of the 37 days, 20,000 times, seed `20261228`, made after the score, gives a 95% interval for the mean of **−21.9 to +37.9 m** ([posthoc-output.txt](../../experiments/resident-close-newcomer/posthoc-output.txt)). 100 m lies above that interval. The redraw does not include echo error. The planned score and the inconclusive verdict stay.

Owner @a-sido, with Cursor Auto. Exploratory: these tables already served [T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566), [T-3175](../../discoveries/newcomer-course.md) and [T-1760](newcomer.md). No discovery changed and the progress bar is unchanged. The clean-beginning turning test of [T-3944](already-clicking.md) remains unrun.

## Why this question

[T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566) asked whether a resident turns towards a track that has just appeared, and found no extra closing of the bearing gap. [T-3175](../../discoveries/newcomer-course.md) asked whether the newcomer heads for the hunters, and found it does not. Neither scored the distance between the resident and the new track. [Come nearer](listener-summary.md) is still hardly tested for a listener.

The clean-beginning turning test was not run. T-3944 required 910 effective listeners and found 447. The published clean rule leaves 104 beginnings, 62 of them with at least one listener, and 138 listener votes at `BLE2018-384`. The frozen plan, lines 9 and 33, says 110 listener votes. That 110 is not the sum of the `listeners` column on the clean rows. No new season has been added to the tables.

## The test

[Plan](../../experiments/resident-close-newcomer/plan.md), frozen in `689d3f6d77` before any pair distance around a listed appearance was computed. Screens for a listed appearance are those of T-4566. A pair is scored only when both whales have depth and range in the appearance minute and the next minute, and the resident has at least one other already followed whale with depth and range in those same minutes. Distance uses the published [pairs.py](../../experiments/whale-minutes/pairs.py) formula.

The prediction was extra closing towards the new track, beyond the resident's closing to the other whales. The claim fails if that excess is at most 0, or if the recorder-day interval lies entirely below +100 m. It is inconclusive if the floor is missed, or if the excess is greater than 0 but the shift p is above 0.05.

## Result

| Step | Count |
| --- | ---: |
| New tracks after the listed-appearance screens | 7,053 |
| Bearing pairs, as in T-4566 | 3,762 |
| Both whales with depth and range in both minutes | 857 |
| With a comparison whale | **586** |
| Recorder-days, recorders | 37, 4 |

| | Equal-day mean |
| --- | ---: |
| Closing to the new track | −1.0 m |
| Closing to other whales already followed | −6.9 m |
| **Excess** | **+5.9 m** |

Shift p = 0.405. Without the busiest day, `BLE2018-508` on 10 September 2018 (121 of 586 pairs), the excess is +5.2 m. Without days of empty `kind`, +2.7 m. Without `BLE2018-508`, +2.5 m.

| Recorder | Pairs | Equal-day excess |
| --- | ---: | ---: |
| `BLE2017-501` | 3 | −1.7 m |
| `BLE2018-384` | 199 | +22.8 m |
| `BLE2018-508` | 195 | +34.1 m |
| `BLE2019-705` | 189 | −25.0 m |

Half the pairs closed on the new track (0.502). The largest day mean is +397 m on `BLE2018-384`, 15 October 2019, from 4 pairs. The smallest is −185 m on the same recorder, 28 October 2019, from 1 pair.

A second program from the plan matches the counts, the primary, the shift p and the verdict. One pair was recomputed by hand: excess −24.677358 m on `BLE2017-501`, `20180206T194331Z`.

**Noted after review, 28 December 2026.** The plan's comparison-whale rule asks for an earlier whale with clicks, depth, range and bearing in minutes `m` and `m + 1`, at least 15 degrees from the resident. It names the Virginia-tick and uneven screens for the new track and the resident, not for comparison whales. `score.py` and `recount.py` also drop a comparison whale that fails those two screens. That rule was found after the score. Without it, and with every other rule unchanged, the count is 595 pairs on 37 recorder-days and 4 recorders, equal-day excess +3.789792 m, shift p 0.4320. The floor is still met and the reading stays inconclusive. The literal plan result is 595 pairs, +3.789792 m and p 0.4320. The original implementation with the extra screens is 586 pairs, +5.883821 m and p 0.4050. Both stay visible. The frozen plan is unchanged. Corrected on 29 December 2026 after the [maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/4578#pullrequestreview-6539457912).

## Limits

- A listed appearance is not a proven start of clicking. [T-3944](already-clicking.md) found a faint train before about half of such beginnings at one recorder.
- Depth and range come from echoes. The published middle error is 6% of the range and 20 m of depth, and two recorders side by side differ by 32 m. A 5.9 m excess sits inside that error.
- Almost every scored pair is at Blake Escarpment. `BLE2018-384` and `BLE2019-705` share several October and November 2019 dates.
- A recorder hearing both tracks does not show that either whale heard the other.
- The turning test after a clean beginning remains unrun.

## Next

A distance test that can see 100 m needs either smaller echo error, or tags with a measured range. The turning test still needs about twice as many clean beginnings.

## Replay

```sh
python3 -I experiments/resident-close-newcomer/score.py
python3 -I experiments/resident-close-newcomer/recount.py
python3 -I experiments/resident-close-newcomer/posthoc.py
```

The post-hoc command does not change the planned score or the verdict.

Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA. Minute tables: @lemonleks, [T-2986](../../tools/whale-minutes.md). No sound is published here.
