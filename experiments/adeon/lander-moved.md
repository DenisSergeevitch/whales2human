# One lander leaned another way in autumn, and we had not noticed

**AMAR384 at Blake Escarpment tilted by about nine degrees between late August and late October 2019. We used one vertical for its whole season, so every depth of these whales was off. With the right vertical no planned verdict changes. And for the first time a second lander confirms our depths: half of the whales lie within 12 m of each other.**

T-2968 · [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968). Correction of our own work by @abarsegov, with a Claude Code agent, on 2026-12-24. The change came out of a search after the fact, not out of a plan. No person has checked it yet.

![Two plots of whale depth by one lander against depth by the other. With one vertical for the season the points scatter around the diagonal, with the vertical of its own weeks they lie on it.](../lander-moved/depth-by-two.png)

## How it came up

AMAR384 and AMAR705 stood about 280 m apart from 28 October to 16 November 2019. We looked for the same whales on both, by the pattern of their clicks. Whales within 4 km of both landers:

| Vertical of AMAR384 | Whales | Half of them within | More than 100 m apart | Correlation |
| --- | ---: | ---: | ---: | ---: |
| One for the season, as published | 122 | 50 m | 18% | 0.94 |
| **That of these weeks, from its own echoes** | 142 | **12 m** | **6%** | **0.98** |

The new vertical knows nothing of AMAR705, so the second lander is a fair judge ([output](../lander-moved/both.txt)). With whales at any distance 43% were more than 100 m apart, now 24%. **Beyond 4 km a depth remains rough.**

## Three clues agree

- **Echoes.** The direct sound of a click and its echo from the surface lie in one upright plane, and the delay foretells the height of the echo. The best date for one step lies between 26 August and 3 October 2019: 9.0 degrees, gain 204. With the days in random order the largest of 40 gains is 86 ([output](../lander-moved/step.txt)). Plane and delay, each alone, show the change too.
- **The horizon.** No whale is below the sea floor. With the vertical of the first months 24% to 30% of the sounds from 28 October on would come from there, with that of the last weeks 4% to 5%. From November 2018 to September 2019 it is the other way round ([output](../lander-moved/horizon.txt)).
- **The second lander**, see above.

| Period | Days | From the published vertical |
| --- | ---: | ---: |
| To 25 September 2019 | 78 | 4.9 degrees |
| 3 to 23 October 2019 | 6 | 1.2 degrees |
| From 28 October 2019 | 14 | 4.9 degrees, 9.8 from the first |

**One step or several, we cannot say.** In October the clues differ from day to day ([blocks](../lander-moved/blocks.txt)), and there the first vertical still puts fewer sounds below the horizon than the last one. We do not know the cause either. The array kept its shape, so the whole lander tilted. **A turn about the upright axis would not show in any of these clues.** It matters for a comparison of courses across the season, not for whales heard together.

## Every number again

[Programs of the repository](../lander-moved/rescore.sh), run on the tracks before and after ([outputs](../lander-moved/scores)). Only AMAR384 changes, so results of other landers stay as they are.

Rows with "AMAR384" rest on this lander alone, the others mix it with those that stood still.

| Page | Measure | One vertical | Three verticals |
| --- | --- | --- | --- |
| [Shared depth elsewhere](../../discoveries/shared-depth-elsewhere.md) | Two whales of one recording, Blake Escarpment | +0.44 (0.38 to 0.52) | **+0.47 (0.40 to 0.56)** |
| [Shared hour](../../discoveries/shared-hour.md) | Depth of a later whale, first seasons | +0.30 (0.17 to 0.42) | **+0.36 (0.25 to 0.46)**, held |
| | The same, less day and strangers | +0.21 (0.11 to 0.32) | +0.28 (0.20 to 0.37), held |
| | The same, planned test | +0.29 (0.22 to 0.43) | +0.29 (0.22 to 0.43), held |
| | Beside the own past, 5 min ahead, part of the error | 7% (3 to 12) | **6% (3 to 9)** |
| | Up and down together, AMAR384 | +0.12 (0.00 to 0.29) | **+0.16 (0.07 to 0.28)**, now as in the planned test on other landers, +0.17 (0.07 to 0.32) |
| | The same less whales of other recordings within 1.5 hours | +0.02 (-0.05 to 0.08) | **+0.09 (0.02 to 0.18)**, but see below |
| [A forecast that looks only back](../../discoveries/shared-hour.md#a-forecast-that-looks-only-back) | Squared error, course: all / far whales | -13.4 / -8.3% | -13.6 / **-11.9%** (far: -16.5 to -7.1) |
| | Depth | -17.9 / -2.7% | -18.0 / **-8.2%** (far: -13.0 to -1.3), but see below |
| | Down or up | -4.5 / -1.5% | -4.2 / -1.3% (far: -3.8 to -0.3) |
| | Pace | -15.4 / -6.1% | -16.1 / -6.7% (far: -12.9 to -1.5) |
| [How far](../../discoveries/shared-reach.md) | Far whales, all three seasons: course / pace | +0.70 / +0.30 | +0.67 (0.30 to 1.09) / +0.27 (0.15 to 0.45) |
| [Opposite ways](../../discoveries/opposite-ways.md) | Depth on opposite ways, all three seasons | +0.49 (0.26 to 0.74) | +0.52 (0.32 to 0.75) |
| [Depth by distance](../../theories/failed/depth-by-distance.md) | Near pairs less far pairs, first seasons | +0.52 (0.36 to 0.67) | +0.40 (0.24 to 0.56), held |
| | The same, planned test | +0.08 (-0.10 to 0.52) | the same, not confirmed |
| [Newcomers](../../theories/failed/newcomer-depth.md) | Slope on the depth of the hunters, first seasons | +0.50 (0.21 to 0.69) | +0.54 (0.27 to 0.70), held |
| [Shared depth](../../discoveries/shared-depth.md) | Same minute, AMAR384 | +0.41 (0.20 to 0.65) | **+0.34 (0.14 to 0.58)** |
| | The same less strangers at the same range, 2018-2019 | +0.41 (0.21 to 0.64) | **+0.29 (0.10 to 0.51)** |
| [Shared course](../../discoveries/shared-course.md) | Common velocity, AMAR384 | +0.159 (0.075 to 0.277) | +0.197 (0.120 to 0.285) |
| | Forecast of the next two minutes, AMAR384 | +5% (1 to 9) | +5% (0 to 8) |
| [Group course](../../discoveries/group-keeps-course.md) | Neighbours, given the older course, all seasons | +0.10 (0.05 to 0.16) | +0.12 (0.06 to 0.18) |
| | The same, given the pooled course | +0.02 (-0.03 to 0.07) | +0.03 (-0.02 to 0.07), still nothing |
| [Side by side](../../discoveries/side-by-side.md) | Everyone in the recording, AMAR384 | -0.23 (-0.43 to -0.04) | -0.21 (-0.38 to -0.04) |
| [Whales of other days at the same place](../../discoveries/shared-reach.md#depth-for-the-record) | Depth of a pair less that of such strangers, 2018-2019 | +0.38 (0.19 to 0.57) | **+0.25 (0.05 to 0.50)** |
| [Tide and depth](../../theories/current/tide-depth.md) | Swing with the main tide, AMAR384 | +54 m (14 to 95) | +49 m (11 to 88) |
| [Dives in step](../../theories/failed/dive-in-step.md) | Extra descents for 100 whales, AMAR384 | +0.1 (-3.2 to 3.6) | -4.0 (-8.0 to 0.6), still none |

The planned tests of course, side by side and same minute used later seasons without this lander. They do not change. The pace of clicks needs no vertical, but following the whales again gives other whales on AMAR384, 1,588 with a pace, before 1,468. So the numbers for pace move a little too. The [forecast table](https://github.com/DenisSergeevitch/whales2human/pull/2331) learns from this lander: with the new tracks another whale takes 20% (4 to 36) off the error of the depth in the test, before 21% (7 to 35). Beside the own past it adds 1.5% (0.0 to 3.0), before 1.4% (0.5 to 2.4).

**The forecast of depth is no firmer for its -8%.** @solucas1 [found](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8067761641) that this table was missing here, and ran it. We get the same numbers. Its weights are learned in 2018-2019, mostly on this lander. The one for the depth of far whales goes from 0.05 to 0.19 and rests on few days: without 3 October 2019, when the clues differ from day to day, it is 0.11 and -5.4% (-8.3 to -1.3) is left. Against each deployment's own average and the hour of the day, @solucas1 finds only 2.6% (-2.1 to 9.7) taken off the error. We then looked for other programs that read the same table and found three. No verdict of theirs changes ([outputs](../lander-moved/scores/after), names with `three-seasons` and `forecast`).

## Studies of others that read our tables

Our first list had left them out, as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/2968#pullrequestreview-6508772128). [`again.py`](../lander-moved/again.py) runs their programs on the corrected tables ([outputs](../lander-moved/scores/again)). **All keep their verdict, but the likeness of 2018-2019 by itself is weaker than it looked.**

| Study | Measure | As published | Three verticals |
| --- | --- | --- | --- |
| [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) by @cheack, every day alike | Depth beyond strangers, all three seasons, planned | +0.29 (0.13 to 0.44), 87 days | +0.30 (0.14 to 0.46), 90 days |
| | 2018-2019 alone | +0.44 (0.21 to 0.68) | +0.45 (0.22 to 0.69) |
| [#2714](https://github.com/DenisSergeevitch/whales2human/pull/2714), every day alike | Neighbours' movement, given the own, planned | +0.56 (0.34 to 0.78) | +0.58 (0.36 to 0.81) |
| | Given the older course too | +0.31 (0.06 to 0.56) | +0.33 (0.10 to 0.57) |
| [#2715](https://github.com/DenisSergeevitch/whales2human/pull/2715), by month | Depth, late less early months | -0.13 (-0.45 to 0.18) | -0.23 (-0.54 to 0.08), still not shown |
| [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716), widened for heavy days | Depth beyond strangers, 2018-2019 | (0.10 to 0.75) | **(0.00 to 0.63), at the edge** |
| | Neighbours' movement, given the older course | (0.03 to 0.18) | (0.05 to 0.19) |
| [#2718](https://github.com/DenisSergeevitch/whales2human/pull/2718), a stay of several days has one vote | Depth beyond strangers, 2018-2019 | (-0.01 to 0.69), on the line | **(-0.05 to 0.73), reaches 0** |
| | Neighbours' movement, given the older course, every day alike | (0.00 to 0.66), on the line | (0.04 to 0.65), clear |
| [#1760](https://github.com/DenisSergeevitch/whales2human/pull/1760) by @AndreyBobrov, newcomers | Odds that a whale leaves after a nearer newcomer, first season | 1.52 (0.96 to 2.68) | 0.95 (0.67 to 1.28). The verdict rests on the second season and stays |

The interval of #2716 for 2018-2019 and ours (0.10 to 0.51) differ because theirs is widened for days of unlike weight.

**Not run again:** [#2289](https://github.com/DenisSergeevitch/whales2human/pull/2289) of @Anarh2404 stops by design if the published rows do not come back, and with these tables they do not. The [tide by pressure](../../theories/current/tide-by-pressure.md) of @NikitaZhidkov needs tide data from outside. Audits of our published tables, such as [turn-audit](../turn-audit), are about those tables and stay as they are.

## Other checks

**Other choices of the vertical.** With two periods, or with verticals from the horizon alone, two whales of one recording of AMAR384 give +0.52 and +0.46. Published +0.42, here +0.51.

**One new difference is not a finding.** In 2018 to 2019 whales of one recording now go up and down more alike than whales of the same hour. The other seasons do not agree: +0.09 (0.00 to 0.30) in 2017 to 2018 and **-0.14 (-0.35 to -0.02)** in 2019 to 2020. All three together give +0.04 (-0.02 to 0.10), and the likeness is as high three minutes apart as in the same minute ([output](../lander-moved/moment.txt)). So it still belongs to the [hour and not to the moment](../../discoveries/shared-hour.md). Looked at after the correction, on seasons we had all seen.

## Other landers

The same search on the eleven others finds no step beyond chance ([output](../lander-moved/others.txt)). AMAR705 stands best, its best step is 1.9 degrees. AMAR532 at Wilmington comes close to chance's limit: 8.8 degrees between January and April 2020, gain 43 against 45. Four landers have so few days that a tilt could hide. So their depths are less sure than those of AMAR384 now.

## What it does not mend

- [One echo in five does not fit](echo-check.md). The misfits hardly change: 14% to September, 26% in October, 11% after. So the tilt was not their cause.
- Ranges of the first season, 2017 to 2018, and of other sites have no second lander to check them.

**For others who use these recordings:** take the three verticals from [`verticals.json`](../lander-moved/verticals.json), in the frame of `scan.py`. Our tables of 2018 to 2019 are there [once more, corrected](../lander-moved/README.md#tables). A calibration for a season needs a check by date.

[Commands](../lander-moved/README.md)
