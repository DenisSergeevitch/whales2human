# Third plan · One whale at a time: is it the dive?

Written on 24 December 2026, after both scores and before this one. @makifag with Claude Opus 5.6. It cannot confirm anything new, for these tags have been used by dozens of pages. It asks how far a known fact explains our result.

## Why

[Quick and slow kinds of call](../../theories/current/quick-slow-recordings.md) tend to different recordings. Two plain reasons are open: other whales were recorded, or the same whales were at another stage of a dive. On a tag the caller is known and so is its depth.

**Known before:** off Dominica 5R1, a quick kind, comes almost only on the steep way down ([T-1947](../../theories/current/way-down.md)), kinds go with the stage of the dive ([F04](../../theories/failed/dive-state.md)), and a caller's older calls help to forecast its next kind even when the stage is known ([T-2265](../../theories/failed/memory-or-dive.md)). So we expect both parts below to come out above zero. Not known is their size in pace.

## Data

The wearer's own calls in [S19A](../../SOURCES.md#s19a-retagged-deployment) with the types given there, and depth from [S06](../../SOURCES.md#s06-depth-and-posture). The stage (down, up, shallow, deep) is that of T-2265, from the ten seconds before the call. Calls credited to two wearers are left out. The pace of a type is its median in S01, as in [plan 2](plan-2.md). So only the choice of kinds counts, not how quickly one kind was made.

A *bout* is a run of a wearer's calls at one stage without a silence of more than five minutes. Bouts of three calls or more count, and tags with two or more of them. That leaves 1,214 calls in 78 bouts on 17 tags of 12 days. 10 tags have bouts both on the way down and near the surface, 11 have two bouts at one stage ([counts](results/one-whale-counts.txt)). Nothing else was seen.

## Score

C = 1 − mean difference in pace inside bouts / mean difference between bouts of the same tag. Tags count equally. 0 means that bouts do not matter.

1. **All bouts of a tag.** If p < .05, quick and slow kinds come apart within single whales, and other whales are not needed to explain it.
2. **Only bouts at the same stage.** If p < .05, something besides the stage keeps them apart. If not, and C is less than half of the first, the stage is enough here. Otherwise undecided.

p by dealing the calls of a tag anew to its bouts, in part 2 only among bouts of one stage, 10,000 times. Random start 20261228.

**Also reported:** the difference in pace between the way down and the surface for each tag, and both C without each tag.

## Prediction

Part 1 above +.3. Part 2 above zero, but less than half of part 1.

## Can it see anything?

Made-up paces on the real bouts, 400 worlds each, 200 deals ([output](results/one-whale-planted.txt)). A push is in units of the spread between calls of one bout.

| Push by stage | Push by bout | Part 1 found | Part 2 found | Part 2 below half of part 1 |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | .06 | .07 | .53 |
| 1 | 0 | .90 | .06 | .95 |
| 0 | .5 | .95 | .87 | .08 |
| 1 | .5 | 1.00 | .88 | .65 |
| 0 | 1 | 1.00 | 1.00 | .01 |

A first run with 100 worlds gave .12 and .14 in the first row. It used a slower version of the program, and with 400 worlds the rate is near the nominal .05.

## Note after the score

The order in which two stages were dealt was not fixed, so the random numbers differed between runs. It is fixed now. The table above is the first run. [The saved output](results/one-whale-planted.txt) is the repeatable one and differs by .03 or less in the rates of discovery, by .06 or less in the last column. In the score only p of part 2 moved, between .0010 and .0014.
