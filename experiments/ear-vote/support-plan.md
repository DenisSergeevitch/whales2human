# Does a fourth receiver add anything beyond the three used for fitting?

28 December 2026 · @alitsvin with Codex · [#4230](https://github.com/DenisSergeevitch/whales2human/pull/4230) · post hoc challenge fixed after seeing the original results, before calculating this baseline.

[The peak-order check](https://github.com/DenisSergeevitch/whales2human/pull/4356) found a local rule competitive on these recordings. It addressed another task. Here a well fitted segment may already have predictable arrivals without adding a fourth receiver.

Keep the [original plan](plan.md), exact fits, eligible emissions, rotations, rankings, fifth scores and offline decision time. Add just one ranking. For each of the three fitting microphones project the direct arrival of every retained emission and compute the same excess coincidence (12 ms inclusive against shifts of ±1 and ±2 s). Keep the original common mask on the two remaining receivers. No further exclusions or edge trimming. Report any fitting-channel windows outside recording support, accounting for ABC's 1.4987 s clock correction. Rank by the arithmetic mean of the three excess rates, including the microphone that supplied a peak. No refit. This deliberately in-sample measure may favor clean or louder tracks. Use the same half quota and tie order.

Require at least five percentage points of equal-rotation gain on the fifth receiver for the original fourth ranking over this baseline and positive means on at least four of five judging receivers. Report overlap, shifted fourth versus baseline, fixed-selection single-minute omissions and same versus different recorder groups for selector and judge. Leave the primary result intact regardless. No independent day, direct-path verification, animal identity or listener inference.
