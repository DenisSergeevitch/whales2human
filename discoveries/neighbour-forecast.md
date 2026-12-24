# T-2331 · What one hunting whale's clicks tell about another's next minutes: how deep, and hardly anything else

You hear one sperm whale hunt. What can you say about the next minutes of another one near it, of which you know nothing?

**How deep it will be, a little.** The clicks of one whale take away **21%** (7 to 35) of the squared error in the forecast of another's depth. The typical miss falls from 202 to 179 m.

**Its way, its pace and its dives, no.** For the sideways speed it is +1.4% (-2.6 to +5.9), for the click pace +0.5% (-3.4 to +4.2), for the speed up or down -1.6% (-5.7 to +1.6).

**The whale's own last two minutes tell far more**, and beside them the other whale adds next to nothing. For the depth we first saw +1.4%. With the whale's own speed up or down in the forecast, 0.1% is left.

So the clicks of one hunting whale tell something about *where* others hunt, and nothing we could find about what one of them does next.

Owner @abarsegov, with a Claude Code agent. [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331). [Plan](../experiments/forecast/plan.md) frozen in 9d6310826, [second plan](../experiments/forecast/learn-plan.md) in 1cc4a8e3f, each scored once. The seasons of the test had been used before for other questions about the same behaviours, so this measures sizes and is no independent discovery. @siriusfreak [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2331#issuecomment-8005851974) the first plan with a second program, got the same numbers, and found that the program had looked ahead in one place. That is repaired [below](#recounted-with-nothing-from-the-future), and the first result stands. The learner has not been checked by a second person.

![Part of the forecast error that goes. Depth: 21% from another whale's clicks, 85% from the whale's own last two minutes. Sideways speed 1.4 and 10%, click pace 0.5 and 37%, speed up or down -1.6 and 23%.](../experiments/forecast/forecast.png)

## One rule for all

We have a dozen pages on what hunting whales share, each with its own scale. Here every behaviour is forecast alike. At each minute we use the two minutes before and foretell the second and third minute after. The error is compared with that of naming what is usual at the place. 100% is a perfect forecast, 0 no help, below 0 harm. The strength of every forecast was fitted on other seasons. The two whales are at least 15 degrees apart, every recording counts alike, and whole days are drawn for the 95% intervals ([output](../experiments/forecast/test.txt)).

| Forecast from | Depth | Sideways speed | Click pace | Speed up or down |
| --- | ---: | ---: | ---: | ---: |
| **one other whale** | **+21.1% (7.4 to 34.9)** | +1.4% (-2.6 to 5.9) | +0.5% (-3.4 to 4.2) | -1.6% (-5.7 to 1.6) |
| all others in the recording | +24.6% (9.9 to 38.9) | +1.8% (-2.7 to 6.8) | +0.1% (-4.4 to 4.4) | -1.8% (-6.6 to 1.9) |
| a whale heard 20 to 90 minutes earlier | +9.4% (2.8 to 15.1) | +2.3% (0.2 to 4.1) | +4.0% (0.1 to 7.8) | +1.5% (-2.3 to 4.9) |
| a whale of another day | 0.0% | +0.2% | 0.0% | -0.7% |
| its own last two minutes | +85.1% (78.5 to 89.1) | +10.5% (2.2 to 18.4) | +36.8% (30.0 to 42.7) | +23.1% (9.5 to 34.5) |
| **What another whale adds to its own** | +1.4% (0.5 to 2.4) | +1.3% (-1.0 to 3.8) | -0.4% (-1.5 to 0.7) | -0.2% (-0.6 to 0.1) |
| Forecasts, days | 3,447, 30 | 3,361, 36 | 20,739, 239 | 3,459, 32 |

Rule 1 of the plan, that one whale tells something about another, **held for the depth only**. We had expected it for the sideways speed and the pace too.

**How does this fit with our other pages?** Hunting whales [share a course](shared-course.md) and [a pace](shared-pace.md). Both stand. But a likeness can be sure and still too weak to be of use. A correlation of 0.2 takes away 4% of the error at best, and less when its strength is taken from other seasons.

## A reaction would have shown

Rule 2 asked about a whale that moves a fifth of the way to what its companion just did. We planted such whales in the development seasons and read off what the companion would then add ([output](../experiments/forecast/plant.txt)).

| | Planted, a fifth of the way | Found, upper end |
| --- | ---: | ---: |
| Sideways speed | 9.0% | 3.8% |
| Depth | 8.8% | 2.4% |
| Speed up or down | 5.1% | 0.1% |
| Click pace | 10.5% | 0.7% |

**Excluded for all four, but only by this straight-line test.** The learner below was tried on the same reaction and leaves it open for both speeds: up or down reaches +5.4% against a planted 4.1%, and for the sideways speed we took the exclusion back. For a tenth of the way the planted numbers are 4.9, 3.5, 0.9 and 4.6%, also above the upper ends. That comparison was not planned.

## A learner finds no more than a straight line

A whale could react only to a close companion, or only to a faster one, and a straight line would miss it. So the second plan let a learner of small decision trees look for anything. It saw depth, vertical and sideways speed of the whale and of its companions together (for the pace the pace alone), their differences, the angle between them and their number. Every season or place was foretold by a learner of all the others ([output](../experiments/forecast/learn-test.txt)).

To be fair, a second learner got whales of another day in the place of the companions. What the true companions are worth is the difference.

| | True companions against strangers | Planted, lowest of three kinds | Verdict |
| --- | ---: | ---: | --- |
| Depth | -0.1% (-0.3 to +0.1) | 2.5% | **such reactions excluded** |
| Sideways speed | -0.1% (-7.2 to +5.6) | 12.0% | excluded by the plan, **open** after the recount below |
| Speed up or down | -0.9% (-7.5 to +5.4) | 4.1% | open |
| Click pace | 0.0% (-0.9 to +1.0) | 9.2% | **such reactions excluded** |

The planted whales closed 20% of the gap to the nearest companion always, or 40% of it only when the companion was within 40 degrees, or 40% only when it was the deeper or faster one. The two seasons disagree about the speed up or down, +7.0% (2.0 to 17.9) and -7.7% (-16.5 to 0.0), so chance is large there.

**A trap worth knowing.** Whales heard 20 to 90 minutes *earlier* did help with the pace, +2.5% (1.2 to 3.8), while companions in the same minutes did not. That looks as if whales of the hour knew more than companions. It is the whale itself, heard before ([output](../experiments/forecast/learn-after.txt), after the score):

| Whale heard 20 to 90 minutes earlier | Adds to the own last minutes |
| --- | ---: |
| within 15 degrees | +3.9% (2.6 to 5.3) |
| 15 to 45 degrees | +1.6% (0.2 to 2.9) |
| 45 to 90 degrees | +1.0% (-1.7 to 3.5) |
| 90 to 180 degrees | -0.3% (-0.9 to 0.2) |
| the same whale by [the spacing of its pulses](https://github.com/DenisSergeevitch/whales2human/pull/2310) | **+2.4% (0.4 to 4.4)** |
| surely another whale | **+0.5% (-0.3 to 1.5)** |

The last two rows are from the entrance of the Gulf of Maine only. In the table at the top the earlier whale stands at least 15 degrees away, which makes this rarer and does not rule it out.

## Recounted with nothing from the future

@siriusfreak read the program against the plan. Three things were not as a reader would think. We repaired them after the score, one after the other ([`strict.py`](../experiments/forecast/strict.py), [straight lines](../experiments/forecast/strict.txt), [learner](../experiments/forecast/strict-learn.txt)). The frozen numbers above stay as they were.

1. **Bearings from the future.** Whether two whales were 15 degrees apart was decided by the whole track, and the speed of the other whale was turned to the bearing of the *foretold* minutes. Now only the last two minutes are used.
2. **3.5 km.** The limit was applied to a whale's middle distance over the whole track, for the sideways speed over three minutes. So 3 to 7% of the minutes in the tables lie farther away. Now the distance in the last two minutes counts, for both whales.
3. **One minute was enough.** "From minutes m-2 and m-1, of m+1 and m+2" was meant as the mean of what there is. In six of ten forecasts at least one of these minutes is missing, for one of the two whales. The last column asks for all four.

What is usual at the place came from recordings that had ended before, as it should. Taking only ended tracks changes nothing.

| One other whale tells | Frozen | Past bearings | And 3.5 km | And all four minutes |
| --- | ---: | ---: | ---: | ---: |
| **Depth** | +21.1% | +20.9% (7.5 to 34.5) | **+23.6% (10.5 to 37.2)** | +30.0% (14.1 to 42.0) |
| Sideways speed | +1.4% | +0.4% (-3.7 to 4.3) | -0.2% (-4.7 to 4.0) | +3.4% (0.7 to 5.4) |
| Speed up or down | -1.6% | -1.5% (-5.2 to 1.4) | -1.8% (-6.1 to 1.6) | +0.7% (-0.4 to 1.8) |
| Click pace | +0.5% | +0.5% (-3.4 to 4.2) | | +4.3% (-0.4 to 8.8) |

- **The verdicts of the first plan stand.** Beside its own past another whale adds +2.1% (1.3 to 2.7) at most, for the depth and before its own speed is known.
- **With all four minutes** a third of the forecasts is left, and the sideways speed reaches +3.4%. That is one of eleven new numbers, seen after the score. It hints that the steadiest tracks share a little more than the table says.
- **The learner:** depth +0.1% (-0.1 to 0.4) and pace -0.3% (-1.1 to 0.6), excluded as before. **Sideways speed +3.7% (-3.2 to 11.3)** against 12.0% for a planted reaction. A number that moves by four points when details change cannot carry a verdict that hangs on less than one. We take this exclusion back. Speed up or down +3.0% (-1.2 to 8.5), open as before.

**On the days:** a day here is a day of one recorder, 239 of them for the pace. The two parts share no recording. But 14 of the 225 dates of the pace test are also dates of other recorders that gave the strengths. Without them one other whale tells -0.2% (-4.4 to 3.6) of the pace.

## Tried to break the depth

Made after the score ([output](../experiments/forecast/depth.txt), [more](../experiments/forecast/after.txt)).

- **What another whale adds is the whale's own movement.** The planned forecast knew the depth of the last two minutes but not that the whale was on its way down or up. With its own speed included its own past gives 94.5%, and another whale adds 0.1%.
- **Is it the distance?** A wrong distance gives a wrong depth, so whales equally far away could look alike. With the usual depth at each distance taken out, one whale still tells +16.1% (2.7 to 28.4).
- **One season, one day?** 2017-2018 gives +23% (7 to 44), 2019-2020 +19% (-7 to 41), alone not sure. Without the heaviest day +22% (5 to 37). Whole weeks drawn: 8 to 37.
- **Other weights:** every forecast alike +21.5%, every day alike +35% (14 to 50).
- **Better strengths?** With strengths fitted on the test seasons themselves, which flatters, one other whale gives 2.1% for the sideways speed and 1.5% for the pace. So the poor result is not a matter of badly chosen numbers.

## What it does not show

- **That whales do not listen.** Only the last minutes were used, for four behaviours of whales that hunt. A reaction within seconds, a rare one, or one to a certain kind of sound would not show.
- **Why they are alike in depth.** One layer of food would do it, and we saw no contact.
- **A second place for the depth.** 3,445 of the 3,447 forecasts come from Blake Escarpment, off Florida. The pace comes from many places. Tags point the same way without this measure: four whales of one group in the Gulf of California [hunted nearer in depth in the same dive](../theories/current/same-depth-again.md) than in dives beside it (@Danikanik), and pairs taken as companions [drifted in depth together](../theories/current/shared-layer.md), undecided against whales apart (@katymyk).
- **Independent proof.** The depth line uses the whole track to smooth the distance, so the own past may look a little too good.

**What would refute it:** a forecast, fixed in advance, that takes away more than a twentieth of the error in a hunting whale's next minutes with the help of another whale's clicks, beside its own last two minutes with its speed.

[Commands](../experiments/README.md#one-table-of-forecasts) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
