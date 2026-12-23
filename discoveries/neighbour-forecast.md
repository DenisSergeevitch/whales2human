# NEW · What one hunting whale's clicks tell about another's next minutes: how deep, and hardly anything else

You hear one sperm whale hunt. What can you say about the next minutes of another one near it, of which you know nothing?

**How deep it will be, a little.** The clicks of one whale take away **21%** (7 to 35) of the squared error in the forecast of another's depth. The typical miss falls from 202 to 179 m.

**Its way, its pace and its dives, no.** For the sideways speed it is +1.4% (-2.6 to +5.9), for the click pace +0.5% (-3.4 to +4.2), for the speed up or down -1.6% (-5.7 to +1.6).

**The whale's own last two minutes tell far more**, and beside them the other whale adds next to nothing. For the depth we first saw +1.4%. With the whale's own speed up or down in the forecast, 0.1% is left.

So the clicks of one hunting whale tell something about *where* others hunt, and nothing we could find about what one of them does next.

Owner @abarsegov, with a Claude Code agent. [NEW, @abarsegov](https://github.com/abarsegov/whales2human/tree/claude/forecast-table). [Plan](../experiments/forecast/plan.md) frozen in 9d6310826, scored once. The seasons of the test had been used before for other questions about the same behaviours, so this measures sizes and is no independent discovery. No second person has checked it.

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

**Excluded for all four.** For a tenth of the way the planted numbers are 4.9, 3.5, 0.9 and 4.6%, also above the upper ends. That comparison was not planned.

## Tried to break the depth

Made after the score ([output](../experiments/forecast/depth.txt), [more](../experiments/forecast/after.txt)).

- **What another whale adds is the whale's own movement.** The planned forecast knew the depth of the last two minutes but not that the whale was on its way down or up. With its own speed included its own past gives 94.5%, and another whale adds 0.1%.
- **Is it the distance?** A wrong distance gives a wrong depth, so whales equally far away could look alike. With the usual depth at each distance taken out, one whale still tells +16.1% (2.7 to 28.4).
- **One season, one day?** 2017-2018 gives +23% (7 to 44), 2019-2020 +19% (-7 to 41), alone not sure. Without the heaviest day +22% (5 to 37). Whole weeks drawn: 8 to 37.
- **Other weights:** every forecast alike +21.5%, every day alike +35% (14 to 50).
- **Better strengths?** With strengths fitted on the test seasons themselves, which flatters, one other whale gives 2.1% for the sideways speed and 1.5% for the pace. So the poor result is not a matter of badly chosen numbers.

## What it does not show

- **That whales do not listen.** Only straight-line forecasts from two minutes were tried, at four behaviours, for whales that hunt. A reaction within seconds, a rare one, or one to a certain kind of sound would not show.
- **Why they are alike in depth.** One layer of food would do it, and we saw no contact.
- **A second place for the depth.** Nearly all of it comes from Blake Escarpment, off Florida. The pace comes from many places.
- **Independent proof.** The depth line uses the whole track to smooth the distance, so the own past may look a little too good.

**What would refute it:** a forecast, fixed in advance, that takes away more than a twentieth of the error in a hunting whale's next minutes with the help of another whale's clicks, beside its own last two minutes with its speed.

[Commands](../experiments/README.md#one-table-of-forecasts) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
