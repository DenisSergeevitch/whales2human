# T-1931 · No sound of a companion was shown to go before a whale's turn

**Nothing shown.** We asked nine sounds of a companion at once whether they go before a turn of a whale: starting to click, falling silent, pausing, speeding up, codas. The whole map gives p = .045. That passes .05 but misses the limit of .03 fixed beforehand.

**Corrected 2026-12-24: with corrected records the map passes that limit, p = .014, and the cell still fails both checks that the plan asks for.** Some depth records of S06 run on after the tag had come off the whale and floated up ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko), and some hold sensor faults ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) by @sergey-nechaev). We ran the programs again with the records cut there and the faults mended, by [cut/sitecustomize.py](../../experiments/two-companions/cut/sitecustomize.py) ([output](../../experiments/two-companions/corrected-records.txt)). By the letter of the plan this reads "something is heard". The plan also says that a cell above the limit has to survive without each date and in the second program. Without 19 March 2015 the map gives p = .54, and the second program p = .14. So we do not claim it. See [With corrected records](#with-corrected-records).

*Added 28 December 2026 by @sergey-nechaev ([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* **the lead below is gone when the [drifting posture](../../discoveries/drifting-posture.md) of seven of these tags is put right too.** The map then gives p = .053 on the corrected records, above the limit of .03, and .344 on the records as published. After a companion falls silent the course moves 7.3° away, not 12.1° (z −2.10, 3.04 needed), and in the second program 3.0°, not 8.0° (p = .385, was .136). That program also counts the clicks of pm13_061b, a whale of another sea. Without them it is 1.4°, not 8.3° (p = .591, was .130). The verdict stays: nothing shown. [Second round of the posture audit](../../experiments/posture-audit/second-round.md)

**Real turns could still have been missed.** We planted turns in the headings after each sound. A turn of 60 degrees after each coda is found by the map in about half of the tries, a turn of 30 degrees in none of ten. After a companion falls silent, 60 degrees are always found, 30 in one or two of ten.
**In 23 of 27 cells a change of 10 degrees in the *mean score* is excluded.** That is not a turn of 10 degrees: a real turn of 30 after each coda moves the score by 3. A whale's mean turn is 30 degrees in a minute.
**The same method sees a whale's own sounds clearly.** After a pause in its own clicks a whale turns 8 degrees more (z = 7.8). That is a check within one tag. It says nothing about clocks between two tags or clicks left out as doubtful.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/course-map/plan.md) · [output with all 27 cells](../../experiments/course-map/output.txt) · [replay](../../experiments/README.md#course-map)

## The test

Ten listeners on five Dominica dates, 26,788 moments ten seconds apart (the third column: four dates, 23,094). The plan and the output speak of eleven, six and 35,504. But `sw16_133b` has no listed clicks to serve as cue, so that date adds nothing. Body direction and depth from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al. 2024, CC BY 4.0), clicks from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and codas from [S19A](../../SOURCES.md#s19a-retagged-deployment), both link only. The sounds are the nine of our first map ([T-1667](https://github.com/DenisSergeevitch/whales2human/pull/1667), open), which asked about dives. A listener's own last turns, depth, speed and clicks are in the forecast, and what the caller itself does is taken out. Chance: each caller's record moved by 10 to 40 minutes, 999 times.

| Sound of the companion | Turn in the next minute | In three minutes | Nearer to the caller's course |
| --- | ---: | ---: | ---: |
| Clicking now | -1.9 | -3.0 | +4.5 |
| Began to click, 1 min | -4.7 (open) | -3.8 (open) | +5.1 (open) |
| Began to click, 5 min | +0.8 | +1.5 | +3.2 |
| Stopped clicking, 1 min | +1.0 | +0.4 | **-11.4 (open)** |
| Stopped clicking, 5 min | +1.4 | +1.7 | -2.4 |
| A pause in the clicks | -0.8 | +0.3 | -2.6 |
| Clicks faster than before | -0.9 | -0.1 | +1.7 |
| Its own coda, 1 min | +1.7 | +2.5 | -0.8 |
| Another whale's coda, 1 min | +3.4 | +2.7 | +1.7 |

Degrees after the sound, less without. "Open": the 95% interval reaches beyond 10 degrees. The single p of each cell is in the output. Of 27, four are below .05 where one or two are expected. The cells for beginning, falling silent and codas rest on 55 to 71 events each.

## The strongest cell

When a companion had fallen silent after steady clicking, the listener's course moved **away** from the companion's by 11 degrees (z = -3.1, needed 3.0 at .05). It is not our finding, for three reasons:

- The rule was .03 for the whole map, because at .05 the map is wrong in 7.8% of seas without any link.
- Without 19 March 2015 (078) the map gives p = .31.
- A second program counts events in place of seconds. In 56 events the difference has the same sign (-10 degrees), with p = .17. Until 24 December its draws came in a different order in each run, which gave .12 to .21. The order is now fixed.

A whale that stops clicking is often about to rise and to turn itself. The course it had is then no longer the one the two share. That is a simpler reading than an answer.

## With corrected records

| | As scored | Cut and mended |
| --- | ---: | ---: |
| Moments, listeners | 35,504, 11 | 29,923, 11 |
| **p of the map (limit .03)** | .045 | **.014** (.020 with fresh seas) |
| Largest cell: companion fell silent, nearer to its course | -11.4 | -12.1 (-19.0 to -5.2) |
| Second cell: companion clicking now, nearer to its course | +4.5 | +7.8 (+3.0 to +12.7) |
| Another whale's coda, turn in the next minute | +3.4 | +4.8 (+1.4 to +8.1) |
| Map without 119, 061, 078, 090, 091, 133 (day of the year), p | .04, .11, .31, .07, .04, .05 | .01, .07, **.54**, .02, .01, .01 |
| Second program, companion falls silent | -7.4 against +3.1, p .17 | -8.0 against +3.0, **p .14** |
| Cells that exclude 10 degrees | 23 of 27 | 22 of 27 |

*Since 28 December 2026 it is no lead any more, see the note at the top.* **What is left is a lead.** While a companion clicks, the listener keeps nearer to its course, and after it falls silent the listener moves away from it. The two cells are two sides of one thing. The simpler reading at the end of the last section holds for both: a whale that stops clicking is about to rise and to turn itself, and the common course ends there. The dates are used up, so only new pairs can test it.

## After an internal review

[review.py](../../experiments/course-map/review.py) turned the listeners' real headings after each event of a made-up time table and ran the whole program again, ten times per row.

| Turn after each event | Score, 1 and 3 min | Its cell below .05 | The whole map |
| --- | ---: | ---: | ---: |
| 30 degrees, companion fell silent | 5 and 6 | 40% | 10 to 20% |
| 60 degrees, companion fell silent | 19 and 21 | 100% | 100% |
| 30 degrees, its own coda | 3 and 3 | 0 to 20% | 0% |
| 60 degrees, its own coda | 7 and 8 | 80 to 100% | 40 to 50% |

The planned sensitivity added the effect to the finished score. 999 fresh seas give p = .040 for the map.

## What this means for the question of the project

- With T-1667 and [the test of codas and common turns](coda-turn.md), the sounds in these lists now have been asked about departure, ascent, depth and course. None carries a next move that we could show.
- **These six dates are used up for such questions.** A new test needs new dates, or sounds that these lists do not hold: buzzes, and the direction a click comes from.

## Limits

- Five dates, reused. Hunting whales mostly.
- Times when it is uncertain who clicked are left out, and those are the closest moments.
- Faster answers than a minute are diluted. A silent listener that only waits would not be seen.
- Both programs were written by the same agent.
