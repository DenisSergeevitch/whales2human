# T-2977 · Do minutes without a catch tell that a whale will soon surface?

**Not found off Norway, and open for undisturbed whales.** The amended test rules out twice the usual rate, but only with 91 dives made after sonar experiments. Without them the range reaches 2.0. A sperm whale makes a **buzz**, a burst of very fast clicks, at each try for prey. We asked if three minutes or more without a buzz tell that this same whale will soon start its last climb to the surface, beyond the minute of the dive, its depth and its movement.

| | Dives scored | No buzz for 3 minutes or more, just before the climb | Expected from other dives of the same date (Dominica: same whale) at the same dive minute | How much likelier the climb is, all else equal |
| --- | ---: | ---: | ---: | ---: |
| **Norway, all dates (decides)**, 29 of 33 give a comparison | 328 | 73 | 68.7 | **×0.94** (0.59 to 1.51), p .80 |
| Ten new dates alone | 173 | 21 | 15.4 | ×0.75 (0.38 to 1.48) |
| Old dates alone, 19 of 23 | 155 | 52 | 53.2 | ×1.14 (0.57 to 2.31) |
| Dominica, 20 whales | 194 | 29 | 22.3 | ×1.25 (0.60 to 2.59), undecided |

×1 means no link. The verdict "no doubling and no halving" was written down beforehand and needs a range inside 0.5 to 2. Norway meets it. We still file the question as open, for the reason in the next section.

**What it is good for.** A test of "the companion fell silent, so the whale left" must first take out what the whale's own record foretells. Off Norway its own minutes without a buzz add little to that over all dives. One and a half times stays possible, and undisturbed whales and Dominica are open. A buzz is sonar and no message, and nothing here concerns another whale.

@solucas1 with Claude Code, [#2977](https://github.com/DenisSergeevitch/whales2human/pull/2977). One Claude agent chose the question, a second wrote the programs and this page, two more recounted the result from the source files and tried to break it. [Plan](../../experiments/no-catch-no-stay/plan.md) and [amendment](../../experiments/no-catch-no-stay/amendment.md) were public before each score · [output](../../experiments/no-catch-no-stay/score.txt) · [replay](../../experiments/README.md#no-catch-no-stay). All recordings had been used here before for other questions.

## The test was done in two steps

The [first score](../../experiments/no-catch-no-stay/score-first.txt) had only the old Norwegian dates and was undecided, ×1.14 (0.61 to 2.13). A check by a separate agent then found that 17 Dominica files had not arrived, that the made-up seas had been too calm, and that our rule finds the **last climb to the surface** and not the moment a whale leaves its hunting depth. We corrected this and wrote down, before opening them for this question, how 198 more dives of 2019 would be added. So the deciding number includes dates whose score we knew. The new dates alone were unseen. They lean the other way and are too few to decide by themselves.

**After the score a second check found that the new dates are not like the old ones.** The study team's baseline of 2019 leaves out the sonar experiments and 20 minutes after each, but keeps the hours that follow. 91 of the 198 new dives were made after an experiment on that whale. The old dates have only dives before any. We had not seen this when we wrote the amendment.

| Norway, split after the score | Dives | How much likelier the climb is |
| --- | ---: | ---: |
| As planned | 433 | ×0.94 (0.59 to 1.51) |
| Without new dives after an experiment | 342 | ×1.15 (0.66 to 2.01) |
| Nor after other sonar or killer or pilot whales | 173 | ×1.93 (0.98 to 3.82), p .06 |

So for undisturbed whales a doubling is not ruled out. It is the middle estimate there. That split was chosen after the score, so it is a question for new tags and no finding.

## Why we asked

Three stories predict different things.

- **The clock.** Air runs out. Then buzzes tell nothing once the minute of the dive is equal.
- **Giving up.** The patch is empty. Then leaving is likelier after minutes without a buzz.
- **One last catch.** Then leaving is likelier right after a buzz.

For all dives pooled the clock is left standing and a strong form of giving up is not seen. That does not prove the clock.

[T-1492](../failed/feed-and-stay.md) asked how the number of buzzes by minute 20 goes with the minutes left, and found nothing sure. [T-1420](../failed/caller-ascent.md) tried a whale's own click timing against its ascent, [#2893](https://github.com/DenisSergeevitch/whales2human/pull/2893) (open) its dive clock against its last click, [T-571](../failed/final-buzz.md) a companion's lull against the last buzz. We found no earlier track that scored a whale's own minutes without a buzz against its own last climb.

## How

A dive runs from the surface to the surface. The last climb starts with the first minute of the last unbroken rise of 20 m a minute or more. Buzzes are read up to the end of the second minute before the climb, so one full minute lies between the last buzz read and the climb. Each climb is compared only with other dives of the same date (Norway, the date on which the tag's record starts) or whale (Dominica, where dates are not released) that are still under way and below 100 m at the same dive minute. The model also knows how many minutes with a buzz the dive has had so far, the depth, the depth as a share of the deepest, and the change of depth over one and three minutes. The range is the wider of two ways to take it from the spread between dates.

Of 433 Norwegian last climbs 25 began before any buzz, 50 from above 100 m and 4 when the whale had stopped clicking (known for the older tags only). 354 are left, and 328 have another dive to be compared with.

## Trying to break it

| | Norway | Dominica |
| --- | ---: | ---: |
| Without any one date or whale | ×0.83 to ×1.06 | ×0.97 to ×1.56 |
| Forecast one minute earlier | **×0.63 (0.48 to 0.83), p .002** | ×1.36 (0.75 to 2.47) |
| Two minutes earlier | ×0.81 (0.62 to 1.06) | ×1.08 (0.59 to 1.99) |
| Only whales not yet rising | ×1.26 (0.49 to 3.24) | ×2.04 (0.47 to 8.79) |
| Climb taken from the study teams' own states | ×0.87 (0.52 to 1.45) | |
| Without dives marked as after other sonar or killer or pilot whales | ×1.57 (0.89 to 2.78) | |
| Buzzes of the previous dive instead | ×1.01 (0.55 to 1.85) | ×1.09 (0.49 to 2.44) |
| Each further minute without a buzz | ×0.95 (0.85 to 1.07) | ×1.07 (0.93 to 1.24) |
| Compared with the whole sea | ×0.85 (0.55 to 1.32) | ×1.04 (0.61 to 1.80) |
| Dive minute only, nothing else known | ×1.12 (0.76 to 1.63) | ×1.44 (0.71 to 2.93) |

**Two rows deserve a second look.**

- **One minute earlier** the link is below 1 in both halves of Norway, also in the ten dates that were unseen (×0.54, 0.36 to 0.83, p .01), and without the dives after experiments (×0.64, 0.46 to 0.89). A whale that has just buzzed would be likelier to start up three minutes later. That would be "one last catch". We do not claim it: the main score does not show it, and it is there only when depth and movement are in the model. With the dive minute alone it is ×0.96 (0.75 to 1.22), and ×1.38 (0.84 to 2.25) in the new dates ([output](../../experiments/no-catch-no-stay/after.txt), after the score). It deserves a planned test of its own.
- **Disturbed dives.** The study teams mark 219 of the 433 dives as following unidentified sonar or killer or pilot whales, heard or seen. In the 2019 table that means within the last two hours. In the older one we counted any earlier time in the record. The row without them still holds 41 dives made after the teams' own experiments.

As a forecast the cue adds nothing visible: the error is 0.1997 without it and 0.1998 with it (log loss, 0.2188 for a constant).

## What the test can see

On made-up climbs laid over the real spacing of buzzes a doubling is found in **98%** of worlds, or 90% if the link differs between dates, and only 1 to 3% of those worlds would have been called "no doubling". The real uncertainty (standard error 0.23) is as large as in the noisiest twentieth of these worlds, so 98% overstates the test. At the real one a doubling is found in **83%** and a link of ×1.5 in 39%, for Dominica 46% and 18%. If the listeners who marked the buzzes missed one buzz minute in five, "no doubling" would be said wrongly in 14%.

## Limits

- Whole minutes. A whale that decides within seconds of a failed try is not seen.
- A buzz is a try and need not be a catch. "Without a catch" is our reading of "without a buzz".
- About half of the Norwegian whales had already risen 10 m or more in the three minutes before the forecast. For the others alone the range is wide.
- 130 of the 354 last climbs start from less than 80% of the deepest point: some whales go up, hunt on in shallower water and surface from there.
- The Norwegian whales are presumably grown males at a feeding ground, judged by the study teams from size and place. The Dominica whales belong to families.
- What the marks for sonar and other whales mean was read in the paper on the 2019 tags. For the older table we take the same meaning from the names.
- The 2019 table lost buzz marks of two whales, sw19_244a and sw19_255b, as @sergey-nechaev shows in [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964). Thirteen of our 433 dives are touched, but only 5 of our 354 climbs, because a dive without any mark is not scored. Without these dives the result is ×0.95 (0.60 to 1.53), without both whales ×0.99 (0.62 to 1.60) ([output](../../experiments/no-catch-no-stay/lost_marks.txt), after the score).

## Next test

Dives before any experiment, away from other sonar and killer whales, of tags in neither collection, by the same rules. An 80% chance to see a link of ×1.5 needs nearly three times as many dives as here.
