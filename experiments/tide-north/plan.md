# Plan: do the whales at the entrance to the Gulf of Maine go with the tide or against it?

@lemonleks with Claude Code (Claude Opus 5.6). Written on 26 December 2026, **before anybody looked at the direction of a ship at these recorders, and before we looked at the direction in which the whales swing.** Program: [tide_north.py](tide_north.py). The question is @abarsegov's.

## Why

@abarsegov [showed](../../discoveries/gulf-course.md#what-a-tide-looks-like) that at the Northeast Channel the bearings of 5,762 whales swing with the main lunar tide, in each of three years. If the water carries the whales, those that are heard together swim alike without knowing of each other. So the tide is a rival of every "whales move together" there. But his page ends: *"North of the recorders is unknown. So the swing with the tide does not show whether whales go with the current or against it."* Even clockwise and anticlockwise were unknown.

Ships tell both. They say by radio where they are. At [28 recorders further south](https://github.com/DenisSergeevitch/whales2human/pull/3158) we compared this with the direction from which their noise comes.

## Question

**In a recorder's own frame the whales' swing points somewhere. Is that where the current goes on the compass?** A whale that swims as it likes in moving water is carried along: then yes. If whales swam against the tide to stay where they are, it would point the opposite way. If the swing had another cause, a recorder that rocks or prey that comes at an hour, it could point anywhere.

## Data

- **Whales:** our tables of [who clicked when](../../tools/whale-minutes.md), recorders `2022`, `2023` and `2024`. They come from another program than the tracks of @abarsegov. A whale counts if it has a bearing in four minutes or more: 1,471, 1,388 and 931
- **Current:** his constants of the main lunar tide (12.42 h), 100 to 200 m below the surface, from NOAA's model of the Gulf, 5 km from the recorders ([tides.json](../tide/tides.json)). Unchanged
- **Ships:** the days are every third from June to September of 2022, 2023 and 2024, fixed before the download, because ship positions reach the place only on some summer days. The recordings, the listening and the fit of north follow the rules of [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) without a change

**What we have seen:** the pages and outputs of @abarsegov, how many ship positions there are on some of these days, and that at three of five recorders of the same project inside the Gulf the level hydrophones are swapped, so that bearings run anticlockwise. No direction of a ship at these three recorders, and nothing of the direction of the whales' swing.

## Method

1. **North and turning sense from ships,** for each recorder by itself. The sense is the way round in which more recordings fit. A north counts if the rule of #3158 gives one: three ships or more, error 3 degrees at most, more than half of the recordings fit
2. **The whales' swing.** For each whale the change of its bearing over its error, at most 3. This is fitted by a constant, a steady current, a recorder that turns with the tide, and the current of the model at its own hour, along and across. The last two give one direction: where north would lie if the whales went with the current
3. **The difference** between this north and the one from ships

## Rule, scored once

We add up the cosines of the differences. Norths taken at random say how often a sum as large comes by chance.

- **With the current:** at most 5% of random norths do as well, and no recorder is off by 90 degrees or more
- **Against the current:** the same for the opposite direction
- **Cannot tell:** otherwise, or if fewer than two recorders get a north

**Printed without a vote:** each recorder with an interval from drawing whole weeks, the share that the tide explains, and the same with the other turning sense.

## What the rule can see

Tides planted in our whales with their drifts shuffled, each recorder with a north of its own, 200 tries for each line ([output](plant.txt)). @abarsegov found that the tide explains 1.6 to 2.1% of the spread.

| The tide explains | Half of the directions are right within | "With the current" | "Against" |
| ---: | ---: | ---: | ---: |
| nothing | 92 degrees | 6.5% | 4.5% |
| 1% | 14 degrees | 95% | 0% |
| 2% | 10 degrees | 99.5% | 0% |
| 3% | 7 degrees | 100% | 0% |

**We expect: with the current.**

## Limits known now

- **The current is a model,** and its direction may be off by some ten degrees. The whales run 0.8 hours before it, as @abarsegov found
- **It is about the average.** That some whales swim against the tide would not show
- **Being carried is not a choice.** A yes says nothing of what whales want, but it says that a shared course at this place needs no company
- With two recorders only a very close agreement can pass, with one nothing can
