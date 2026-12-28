# Plan: do the bearings of whales at the entrance to the Gulf of Maine swing the way the tide flows, or the opposite way?

@lemonleks with Claude Code (Claude Opus 5.6). Written on 26 December 2026, **before anybody looked at the direction of a ship at these recorders, and before we looked at the direction in which the whales' bearings swing.** Program: [tide_north.py](tide_north.py). The question is @abarsegov's. This is the second version. The [first](https://github.com/lemonleks/whales2human/blob/db7729b628/experiments/tide-north/plan.md) was attacked by another model with made-up data, see [below](#what-another-model-broke).

## Why

@abarsegov [showed](../../discoveries/gulf-course.md#what-a-tide-looks-like) that at the Northeast Channel the bearings of 5,762 whales swing with the main lunar tide, in each of three years. If the water carries the whales, those that are heard together drift alike without knowing of each other. So the tide is a rival of every "whales move together" there. But his page ends: *"North of the recorders is unknown. So the swing with the tide does not show whether whales go with the current or against it."* Even clockwise and anticlockwise were unknown.

Ships tell both. They say by radio where they are. At [28 recorders further south](https://github.com/DenisSergeevitch/whales2human/pull/3158) we compared this with the direction from which their noise comes.

## Question

**At the hour at which the current flows, do the bearings change as they would if the whales went with it, or as if they went the opposite way?** We only see how the direction to a whale changes. Whether it swims or is carried this cannot tell.

## Data

- **Whales:** our tables of [who clicked when](../../tools/whale-minutes.md), recorders `2022`, `2023` and `2024`. They come from another program than the tracks of @abarsegov. A track counts if it has a bearing in four minutes or more, also where the whale was silent and the table bridges the gap (461 of 19,426 minutes): 1,471, 1,388 and 931 tracks. A whale can have several
- **Current:** his constants of the main lunar tide (12.42 h), 100 to 200 m below the surface, from NOAA's model of the Gulf, 5 km from the recorders ([tides.json](../tide/tides.json)). Unchanged
- **Ships:** all days are fixed: every third from 1 June to 29 September of 2022, 2023 and 2024, 41 a year. Days that the server does not have are not replaced. Every ship counts that passes by the rules of #3158 (one ship within 10 km, faster than 3 knots, no other within two and a half times its distance), each day in its two nearest recordings

**What we have seen:** the pages and outputs of @abarsegov, how many ship positions there are on some of these days, and that at three of five recorders of the same project inside the Gulf the level hydrophones are swapped, so that bearings run anticlockwise. No direction of a ship at these three recorders, and nothing of the direction of the whales' swing.

## Method

1. **North and turning sense from ships,** for each recorder by itself, with [`gulf.py north`](https://github.com/lemonleks/whales2human/blob/095f6b86fb/experiments/whale-minutes/gulf.py). It fits all recordings twice, with the hydrophones as in our table and with the two level ones swapped (a bearing b is then 90 - b). **A recorder counts if exactly one of the two gets a north by the rule of #3158 and more recordings fit it than the other.** That rule asks for three ships or more, an error of 3 degrees or less when one ship is taken out, more than half of the recordings within 15 degrees, half of the directions within 3 degrees, and a clock off by 90 s or less
2. **The whales' swing.** For each track the change of its bearing over its error, at most 3. This is fitted by a constant, a steady current, a turn in step with the tide, and the current of the model at its own hour, along and across. The last two give one direction: where north would lie if the bearings swung with the current
3. **How far off:** this north less that of the ships, for each recorder, and the mean direction of these

## Rule, scored once

**"The same way as the current"** needs all of these, and "the opposite way" the same around 180 degrees:

- the mean is within 45 degrees of the current
- its 95% interval stays within 90 degrees: 4,000 draws, seed 0, of the weeks of each recorder and of north of the ships with its error as a standard deviation
- each recorder is within 90 degrees
- the mean is within 90 degrees also without the busiest week of each recorder, because the five busiest weeks hold 35 to 61% of the tracks

Otherwise, or with fewer than two recorders: cannot tell. All recorders with a north take part, in the order of the years.

**Printed without a vote:** the same with a recorder that turns by degrees in step with the tide and not by errors, the share that the tide explains at each recorder, and the interval of each.

## What an answer is worth

Made-up causes in our tracks with their drifts shuffled, each recorder with a north of its own, 1,000 tries for each line ([output](first-outputs.txt)). The share is what we plant before the largest values are cut. @abarsegov found that the tide explains 1.6 to 2.1%.

| Cause | Same way | Opposite way | Cannot tell |
| --- | ---: | ---: | ---: |
| Nothing | 1.6% | 1.2% | 97.2% |
| Nothing, two recorders | 2.0% | 1.8% | 96.2% |
| The tide, 1% | 98.4% | 0.0% | 1.6% |
| The tide, 2% | 99.9% | 0.0% | 0.1% |
| The tide, 3% | 100.0% | 0.0% | 0.0% |
| Something with one unknown direction, the same in all years, 2% | 25.0% | 24.8% | 50.2% |
| Whales that swim up and down the channel at an hour of their own, 2% | 32.8% | 34.4% | 32.8% |
| The tide in the busiest week of each recorder only, 2% of this week | 8.0% | 0.2% | 91.8% |

- **Mere noise** gives one of the two answers in 2.8% of these tries, with two recorders in 3.8%
- **Another cause with a compass direction of its own** would be shared by all three years, and falls into "the same way" in one case of four. So against such a cause a yes counts for little: a factor of four in these made-up cases, and no more. Three recorders are not three proofs
- **Whales that swim up and down the channel with the tide by their own will look the same** as whales that are carried
- A tide seen in a few busy weeks only passes seldom

**We expect: the same way as the current.** The opposite way would speak against whales that simply drift with this current.

## Limits known now

- **The current is a model,** and its direction may be off by some ten degrees. The whales run 0.8 hours before it, as @abarsegov found
- **It is about the average.** That some whales move against the tide would not show. Nor would whales that swim against it just enough to stay where they are: they do not move at all
- **A recorder that rocks in the tide** can imitate a swing if its size goes with the direction. The other model could build such a case. We know of no sign that it happens here

## What another model broke

GPT-6.3 Astra attacked the [first version](https://github.com/lemonleks/whales2human/blob/db7729b628/experiments/tide-north/plan.md) as soon as it was public, with made-up data only. Signs and geometry were right: a made-up whale carried by the current gives north to the ninth digit, mirrored or not. What changed:

- **The 5% was wrong.** It counted three recorders as three proofs. A cause with one unknown direction passed in 26% of its tries. The rule now looks at the mean, and the table above says what a yes is worth
- **Being carried and swimming the same way cannot be told apart.** The first version said that a yes would show that a shared course needs no company. That is gone
- **One busy week could decide.** Now the mean has to hold without it
- **At a mirrored recorder that leans** the bearings of near ships were up to 5 degrees off. `gulf.py` now mirrors the finished bearings
- **What counts as a north, which ships, which days, which minutes** was not written down in full

## Outcome

Scored once on 26 December 2026 at 11:19 UTC, with this plan as it stood in [faa990e20](https://github.com/lemonleks/whales2human/blob/faa990e203/experiments/tide-north/plan.md). **The same way as the current:** mean -8 degrees (-34 to +18), `2023` +7, `2024` -24 ([output](first-outputs.txt), [north from ships](north.txt)). Both hear the world mirrored. `2022` had two usable ships only and did not count.

## Added after the score: a forecast for the third recorder

*Written before the ships of these days were heard.*

At `2022` we now let the whales speak first. If they go with the current there as at the other two, north must lie at

- **-168 degrees (-216 to -119)** if bearings run anticlockwise, as at the two others,
- **-22 degrees (-73 to +8)** if they run clockwise.

Then we listen to ships on all other days from 1 June to 30 September 2022, 81 days, and fit north from these and the first 41 days together, by the same rules. **Held** if the recorder gets a north and it lies within 45 degrees of the number above for its turning sense. A direction taken at random would do so in one case of four. **Failed** if it gets a north elsewhere. Without a north the question stays open, and no further days are added.

What we have seen: of the first days, seven recordings of a few ships. Five of them, of two ships, fit a north of -152 anticlockwise, but only with a clock that is wrong by eight minutes, so this is no north.

### Outcome of the forecast

Heard and fitted on 26 December 2026 at 11:36 UTC, 15 minutes after [the commit with the forecast](https://github.com/lemonleks/whales2human/blob/9816d0f5c4/experiments/tide-north/plan.md). **Held.** Of 34 recordings of ships 28 could be used. Eleven ships in 20 of them give `2022` a north of **-142 ± 1 degrees, anticlockwise** ([output](north-2022.txt)). The whales had said -168, which is 27 degrees away. The other way round 8 of 28 fit, and no north.

This fit holds the first dates too, as planned, with the two ships that had hinted at -152. On the 81 new dates alone nine other ships give -141 ± 1 (15 of 21 recordings). That check was not planned.

All three together, which has no vote: mean -15 degrees (-38 to +10), by all conditions of the rule the same way as the current ([output](first-outputs.txt)).

## Added after the score: the axes of the model

*26 December 2026, 15:55 UTC.* The table of the tide that this plan names gives the current along the axes of the model's grid. We and its author took them for east and north. At this station the grid lies turned by 31.99 degrees, as `angle` in the model's own files says. @abarsegov found it and [told us](https://github.com/DenisSergeevitch/whales2human/pull/3356#issuecomment-8096803772) at 15:39 UTC. We turned the table and ran everything again. Rules, whales and ships are the same.

| | As first scored | With true axes |
| --- | ---: | ---: |
| `2023` | +7 | +39 |
| `2024` | -24 | +8 |
| Mean | -8 (-34 to +18) | +24 (-3 to +50) |
| Without the busiest weeks | -7 | +25 |
| `2022`: north from the whales, ships say -142 | -168, foretold, 27 degrees off | -136, worked out again after the ships were known, 5 degrees off |

The answer by the rule is the same, and the forecast holds as before. All numbers further up are as first written. The [first outputs](first-outputs.txt) are kept.
