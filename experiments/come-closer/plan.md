# Plan: does another whale come closer after a whale feeds?

Written on 2026-12-22 before the score. **Exploratory**: one day, three whales, recordings used here before.

**Question.** A rapid click series (buzz) marks a likely catch and may carry to a companion. If companions listen for food, the distance between them should shrink after a buzz.

**Closest results.** [Measured companion](../../theories/failed/measured-companion.md) and [horizontal closing](../../theories/failed/closing-range.md) use the same distances to forecast depth. Neither scores the distance after a buzz. [#1444](https://github.com/DenisSergeevitch/whales2human/pull/1444) asked this question on buoys and had no scorable case. [#1655](https://github.com/DenisSergeevitch/whales2human/pull/1655) scores dive phases after buzzes.

**Data.** Depths and pair distances of three whales on 11 September 2002, read from the plot in [S344L](../../SOURCES.md#s344l-three-tag-distances), and minute marks of probable feeding buzzes from [S174G](../../SOURCES.md#s174g-gulf-trio), 11:15 to 15:30. Clock and reading rules of [#344](https://github.com/DenisSergeevitch/whales2human/pull/344), unchanged.

**Row.** Each minute in which whale A is at 300 m or deeper, for each companion B, with the distance measured 4 min before, now, 1 min and 6 min later. Horizontal distance, depth difference removed.
**Outcome.** Closing speed from 1 to 6 min after the minute. **Cue.** A mark of A in that minute.
**Held.** Pair, closing speed over the 4 min before, distance now, whether B is deep.
**Chance.** Each whale's marks turned round within its own deep minutes, 9,999 times, by at least ten. This keeps runs of marks and keeps them deep.

**Rule.** Closer: extra closing above zero and one-sided p ≤ .05. Otherwise not shown. If the two-sided p is ≤ .05 with the distance growing, we report that as contrary to the prediction. If closer, it is a lead on one day, never a finding.

**Rivals.** Both whales go to the same prey, or gather on the way up. A placebo scores the five minutes that end **before** the mark: approach there too means shared prey and not a response. Another row holds the minutes since A went deep.

**What it cannot say.** Distance belongs to the pair, so we do not see who moved. Nobody measured that the buzz was heard. Distances exist only while clicks were heard on both tags. Air guns sounded during part of these hours.

**Power** in [plan-output.txt](plan-output.txt), from turned marks only. **Seen before writing:** counts of marks and of measured distances, and the spread of distance changes. Marks and distance changes were never put together.
