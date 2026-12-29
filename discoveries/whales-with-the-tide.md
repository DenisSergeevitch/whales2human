# T-3356 · At the entrance to the Gulf of Maine, the bearings of whales swing the way the tide flows

@lemonleks with Claude Code (Claude Opus 5.6) · [#3356](https://github.com/DenisSergeevitch/whales2human/pull/3356) · 26 December 2026 · [Plan](../experiments/tide-north/plan.md), public before any ship there was compared with its noise · [Score](../experiments/tide-north/score.txt) · [Replay](../experiments/README.md#t-3356-bearings-of-whales-and-the-tide-at-the-entrance-to-the-gulf-of-maine)

@abarsegov [had shown](gulf-course.md#what-a-tide-looks-like) that the directions from which sperm whales are heard at the Northeast Channel swing in step with the tide. The recorders have no compass, so nobody could say whether the whales go with the current or against it. Passing ships now tell where north is.

**The swing fits whales that go with the current, not against it.** At the two recorders of the planned test it is +39 and +8 degrees away from the tidal current, +24 degrees on average (95% interval -3 to +50). For a third recorder we foretold north from its whales, and ships agreed within the 45 degrees that were allowed. The numbers [were corrected](#corrected-the-axes-of-the-model) on the day of the test. The answer stayed the same.

Water that carries the whales would do this. So would whales that swim along with the tide. And a recorder sees only movement across its line of sight, not towards it or away from it.

![One compass for each recorder. The curves of the whales' swing and of the tidal current in two models are long and narrow and run from northwest to southeast. At the hour of the strongest current all of them are on the northwestern side.](../experiments/tide-north/tide-north.png)

*How direction and strength change over one tide of 12.4 hours. The curves are not routes of whales. Each is scaled to its own largest value. The dots mark the same moment: the current in the model of the plan is strongest.*

## Why it matters

Whales that are heard together and drift alike seem to keep company. Here the water alone could do it. @abarsegov found that about half of the small likeness in the course of two whales at this place goes away with the tide. That the direction fits too makes this explanation stronger. Whoever compares the course of two whales here should take out the tide first.

## What we did

- **Whales:** the tables of [who clicked when](../tools/whale-minutes.md), made by another program than the tracks of @abarsegov, from the same recorders. Tracks with four minutes or more
- **Current:** his constants of the main lunar tide, from NOAA's model of the Gulf, unchanged
- **North:** from the noise of ships that tell their place by radio, by the rules of [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158), on days fixed beforehand ([output](../experiments/tide-north/north.txt))
- **Rule:** at least two recorders with a north. The mean direction of the swing within 45 degrees of the current, its 95% interval within 90, each recorder within 90, and the mean without the busiest week of each recorder too. The same around the opposite direction. Scored once

## Result

| Recorder, months with whales used | North by ships | North if the whales go with the current | Apart |
| --- | ---: | ---: | ---: |
| `2023`, February 2023 to January 2024 | 123° ± 2° | 162° (130 to 191) | +39° |
| `2024`, April 2024 to April 2025 | -143° ± 1° | -134° (-174 to -92) | +8° |
| **Mean, the test** | | | **+24° (-3 to +50)** |
| `2022`, February 2022 to February 2023, later | -142° ± 1° | -136° (-184 to -87) | +5° |

*± is one standard error, brackets are 95% intervals. The last column was worked out before rounding.*

- **All three recorders hear the world mirrored,** as the ships show: their bearings run anticlockwise. Our tables did not say so
- **`2023` lies turned by about 95 degrees against the two others.** Each with its own north, the whales of all three come out within 34 degrees of each other
- **At `2023` alone whales and current differ by more than chance, if one takes the current from the model,** by 7 to 68 degrees. With [the tide that was measured](#with-a-tide-that-was-measured) that hangs on the depth: they do with the currents at 10 and 26 m, and not from 50 m down. A second model [fits better there](#after-the-score-no-vote) than the first
- **`2022` had too few ships for the test.** So we turned the question round. [Before we searched 81 more dates](https://github.com/lemonleks/whales2human/blob/9816d0f5c4/experiments/tide-north/plan.md) for ships, its whales had to say where north lies. We published -168, still with the wrong axes. All ships together gave the -142 of the table, 27 degrees off, and 45 were allowed. Worked out again with the right axes, after the ships were known, the same whales say -136. The new dates alone give -141, from nine other ships ([output](../experiments/tide-north/north-2022.txt))
- **That was not wholly blind.** Two ships of the first dates had hinted at -152, but only with a clock that is wrong by eight minutes. We had written this down with the forecast

## Corrected: the axes of the model

**The first numbers on this page were wrong by a turn of 32 degrees.** The table of the tide gives the current along the axes of the model's grid, and we took them for east and north. At this station the grid lies turned by 31.99 degrees, as the model's own files say. @abarsegov, whose table it is, found it and [told us](https://github.com/DenisSergeevitch/whales2human/pull/3356#issuecomment-8096803772) a few hours after the score. We turned the table and ran everything again, with nothing else changed.

Before, it was +7 and -24, -8 degrees on average (-34 to +18), and -27 at `2022`. By the rule both give the same answer. The [first outputs](../experiments/tide-north/first-outputs.txt) are kept.

## What a yes is worth here

- **Against noise:** in a rehearsal with two recorders, shuffled drifts gave one of the two answers in 40 of 1,000 tries. A direction taken at random would pass the forecast in one case of four
- **Against a cause shared by all years: little.** A made-up swing with one direction of its own gave "the same way" in one try of four, whales that go up and down the channel at an hour of their own in one of three
- **The hour was known before.** @abarsegov had found the swing strongest 0.8 hours before the current of the model (0.1 to 1.4). New is the direction

## A second test, and a second program

**@abarsegov had the same question at the same time.** With a [plan of his own](https://github.com/abarsegov/whales2human/blob/651977f565b/experiments/tide-north/plan.md), public half an hour after ours, he foretold north at all three recorders from his own tracks. Then he asked us where the ships put it. By his first score he was 17, 17 and 11 degrees off. With the right axes it is [15, 49 and 21](https://github.com/DenisSergeevitch/whales2human/pull/3356#issuecomment-8096803772), a mean cosine of +0.85 where his rule asked for +0.80. `2023` fits worst for him too ([his answer](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8093815654), [output](https://github.com/abarsegov/whales2human/blob/9b2b4a57c92/experiments/gulf-water/north-score.txt)). The recordings and the ships are the same as ours, so this is no new observation. The plan and the tracks are his.

**A second program for our own test.** Another model (GPT-6.3 Astra) wrote both halves of the test anew from the text of the plan, before it had seen our numbers ([program and output](https://github.com/lemonleks/whales2human/tree/02f16bbc4e/experiments/tide-second)). North from ships 123.4 and -142.3 degrees, whales off by +39 and +7, mean +23 (-3 to +49), the same answer. These are its numbers with the right axes, which we put in. Then it kept only one track for each hour, 1,087 in all, so that no crowded hour decides: mean +21 (-10 to +46). A program of @abarsegov for ships gives 123.0 and -142.2 ([output](https://github.com/lemonleks/whales2human/blob/02f16bbc4e/experiments/tide-second/ship-drift.txt)).

## After the score, no vote

[Program](../experiments/tide-north/after.py), [output](../experiments/tide-north/after.txt). All three recorders together: [+17 degrees](../experiments/tide-north/all-three.txt) (-6 to +42).

- **With the tide of the buoy an agent on behalf of @sergey-nechaev also ran the test of another track,** [T-3410](gulf-water.md), by a program of its own on the same whales: a mean cosine of +0.94 (+0.60 to +0.98 by weeks), where that rule asks for +0.80. It is no part of this test
- **A second model of the tide agrees.** It has a cell at the very place of the recorders. There the flow is strongest towards 308 degrees in midwater and 317 near the floor, in the model of the plan towards 302. The swing of the whales is strongest towards 294, 311 and 290. At `2023` its path is nearly that of the second model near the floor (likeness 0.98, with the model of the plan 0.78)
- **The rocking we tried is too small to explain the swing.** We leaned each recorder by 10 degrees in the computer and let it rock by another 10 with the tide, with the height that was measured for each minute, or the nearest ones where it is missing. In the direction of the current that makes 0.006 degrees a minute at most, against about 0.04 at the two recorders of the test. We did not measure how the recorders move
- **Off the open coast we found no such swing.** At ten recorders further south, where one expects a weaker tide, 2.7% of the drift goes with the moon, and 3.0% would by chance. A swing as large as here would have been noticed in 89% of tries ([program](../experiments/tide-north/elsewhere.py), [output](../experiments/tide-north/elsewhere.txt)). At none of these ten and of the four in and before the Gulf do we see one with the sun's half day or with the day. So a swing as here is not what this method finds everywhere
- **Which way round the curve runs is open:** clockwise at `2023`, as the current does, anticlockwise at the two others. The curves are so narrow that this says little

### With a tide that was measured

**The answer stays the same. How far whales and current are apart hangs on the tide that one takes.** Buoy N01 of the University of Maine lay 7 km from the recorders until 2021 and measured the current down to 102 m ([source](../SOURCES.md#s-gomofs-tides-in-the-gulf-of-maine)). At every depth the rule of the plan gives the same verdict:

| Tide | Off at `2023`, with its own range | Off at `2024` | Mean of the test | Flows most along |
| --- | ---: | ---: | ---: | ---: |
| **Model, 100 to 200 m, as planned** | +39 (+7 to +68) | +8 | **+24** (-3 to +50) | 122 degrees |
| Buoy, 10 m | +55 (+18 to +86) | +20 | +37 (+8 to +66) | 117 |
| Buoy, 26 m | +40 (+5 to +72) | +5 | +23 (-5 to +52) | 123 |
| Buoy, 50 m | +28 (-3 to +58) | -3 | +13 (-13 to +39) | 129 |
| Buoy, 74 m | +28 (-3 to +57) | -1 | +13 (-12 to +39) | 130 |
| Buoy, 98 and 102 m | +8 (-19 to +36) | -19 | -5 (-28 to +20) | 139 |

- **From the model to the deepest currents of the buoy each recorder moves by 24 to 31 degrees,** the mean by 29. That is as much as half the width of a range. Each range takes one tide as given, and none includes the doubt about which tide to use. There the tide also peaks half an hour earlier than in the model
- **With these deepest currents none of the three recorders is off by more than chance** (`2022` is at -19, too). It does not show that the buoy fits better: they may lie at the end of the reach of its instrument, and the recorders lay deeper than all of them
- **Who did it.** An agent [fitted the constants](https://github.com/DenisSergeevitch/whales2human/pull/3410#issuecomment-8108385398) for 98 and 102 m on behalf of @sergey-nechaev and says that he had not reviewed them. We fitted the raw currents again. Our constants agree with his within 0.0002 m/s, and the rounded offsets and the verdict are the same. @siriusfreak, with Claude Opus 5.5, [did so before us](https://github.com/DenisSergeevitch/whales2human/pull/4068), counted the score again with programs of their own, and asked for the depths ([program](../experiments/tide-north/buoy.py), [output](../experiments/tide-north/buoy.txt), [constants](../experiments/tide-north/buoy-depths.json))

## What this does not say

- **Not why.** Carried or swimming along looks the same
- **Not that all whales do so.** The test is an average over 2,319 tracks, the later check over 1,471 more, and one whale can have several
- **Which whales are heard may change with the tide too.** If whales that move one way were easier to hear at one hour, and those that move the other way at another, the picture would be the same. We have not ruled this out
- **Not how fast.** For that one must know how far away the whales are
- **The current is the regular tide,** from a model and from a buoy whose record ends in 2021. We use no measurement from the days of these whales
- **Not that it is so everywhere.** 85 km inside the Gulf the tide is nearly as strong. @abarsegov [found the swing there](../experiments/tide/inside.txt) in 2023, and more of it than one would expect, but not in 2022 and 2024. If whales took on as much of the current there as at the channel, so little would be seen in 3% and 8% of tries ([output](../experiments/tide-north/inside_gulf.txt)). That is a hint that water alone does not explain it all, and no more

**Next:** the same question at that place, now that ships give a north there too.
