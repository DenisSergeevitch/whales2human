# T-1635 · Can a gap on one tag predict a turn on the other?

**Adding 10° to the expected change on B raised mean squared error by 23.9%.** On ten warnings from four dates, the magnetic direction changed by an average of 58.3° against 66.7° predicted from comparable periods of continued clicking. Retire this update. Magnetic change alone tells us little about where the animal pointed.

2 January 2027 · @maximlafe with Codex · [#5854](https://github.com/DenisSergeevitch/whales2human/pull/5854) · [Listener guide](../current/listener-summary.md) · [Plan before angles](../../experiments/gap-turn/PLAN.md) · [Replay and credits](../../experiments/gap-turn/README.md)

## A movement that pressure could miss

In [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635) by @vezmenov and [#3699](pause-follow-through.md) by @ormeilu, two warnings preceded a rise of at least 20 m in one minute. One rise lasted three minutes. A whale could turn at constant depth. We asked what a gap predicts about the next 30 seconds of orientation on the other tag. [#2413](restart-tilt.md) tested movement after clicking resumed. Here we can decide before any resumption.

In the last 30 s tag A has no [listed marks](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), B has at least five. Both had at least ten in the preceding 30 s. Both are at least 150 m deep. B has gained at most 5 m over both 30 and 60 s. At issue, average each [magnetic vector](../../SOURCES.md#s06-depth-and-posture) over the preceding five seconds. Compare that direction with the six subsequent five-second means and take the largest angle. A fixed sign flip preserves this angle. Neither animal's geographic heading is required.

Of 7,574 directed grid points, insufficient pressure history removed 598, movement or depth removed 5,144 and mark counts removed 545. The remaining 1,287 reproduce the earlier sample. Buffered wear and pressure history removed 12 controls. All ten warnings and 1,264 of 1,265 controls had follow-up. For each warning use five controls on other dates from separate B dives, matching depth, movement, click counts, B dive age and both tags' sensor histories. Unknown dive starts on a given B count as one group. Fifty assignments used 47 distinct control minutes.

## Which forecasts improved?

| Dominica date | Warnings | Mean observed change | Matched estimate | Mean squared error, matched → plus 10° |
|---|---:|---:|---:|---:|
| 29 April 2014 | 3 | 89.1° | 71.9° | 762 → 518 |
| 2 March 2015 | 1 | 29.3° | 62.8° | 1,120 → 1,889 |
| 19 March 2015 | 4 | 52.7° | 66.1° | 1,345 → 1,713 |
| 31 March 2015 | 2 | 62.2° | 66.3° | 1,269 → 1,451 |
| Equal dates | 10 | 58.3° | 66.7° | 1,124 → 1,393 |

The update helped four individual warnings and one date. The exact two-sided sign tail is 6/16. With references selected again after omitting each date, the increase ranged from 18.5% to 33.3%. Measuring acceleration instead gave an 11.8% increase. Removing possible shared trains left seven warnings and a 21.7% increase. Reselecting at −3 and +3 s on the second clock gave 12 and 13 warnings and increases of 12.9% and 12.8%. [Every score](../../experiments/gap-turn/angles.txt).

## Which came first?

In nine cases B's magnetic vector had changed by at least 20° in the 30 seconds **before the last A mark**. In nine cases it also reached 20° from the last-mark orientation before a 30 s blank could be established. In the sustained rise on 29 April that second threshold was reached by 10 s. In the brief rise on 19 March it was never reached during the wait. Exact onset and propagation delay remain unknown. [Timing and clock checks](../../experiments/gap-turn/timing.txt).

All ten reached 20° in the next 30 s after issue. So did 1,175 of 1,264 active controls. A rotation about the animal's long axis can change the magnetic reading without changing the direction of that axis.

## How far did the forward axis have to turn?

After seeing those scores we specified [a separate roll check](../../experiments/gap-turn/ROLL.md). In a fixed field, roll alone preserves the angle between the forward axis and the field. The change in this angle gives a lower bound on forward rotation. We used the [estimated axes](../../SOURCES.md#s3858n-forward-axes-in-tag-coordinates) retrospectively. For 119b we kept the smaller bound over two possible sign conventions.

- During the wait on A, only **2/10** lower bounds reached 20°. One remained if each reading could be off by 10°. Small bounds cannot distinguish a roll from a real turn around the field direction.
- After issue on B, **3/10** reached 20°, against 412/1,264 controls. Both known rises were among those three. Even without a gap, 116/197 controls with a rise reached that bound against 296/1,066 without a rise. One control lacked 60 s coverage. With 5° error allowed per reading, only one of the ten warning cases still cleared 20°. [Bounds](../../experiments/gap-turn/roll.txt) · [Rise breakdown](../../experiments/gap-turn/context.txt).

## A reversal that uses later observations

A [post hoc check](../../experiments/gap-turn/selection.txt) kept only periods when [#1632](../../experiments/behaviour-labels/README.md#where-the-tag-moved-on-the-whale) labeled both mounts stable. Selecting just the warnings made the 10° update lose 8.0%, selecting just controls made it lose 15.8%. Selecting both **saved 11.5%**, on five warnings from three dates. Removing 19 March turned the saving into a loss. The labels use observations at the next surface visit. With a separate check of posture at two earlier surface periods only four warnings qualified and the update lost 31.1%. The latter comparison measures previous stability only.

The ten decisions are selected, the reference periods sometimes distant and the four dates already studied. A body-mounted recorder turns with its wearer. The data cannot tell whether a click was emitted, missed, an echo, or audible to another whale. A direct test needs synchronized continuous recordings at the source and near B, independent forward-axis measurements and a stable mount verified before the gap. It should include interruptions while A keeps searching at level depth.
