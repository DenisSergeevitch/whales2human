# T-2725 · Two accepted findings, checked again: the shared course and most of the forecast come back, two sentences do not

Several findings on [the front page](../README.md#discoveries-so-far) rest on one set of whale tracks, made by one author's program from recordings at Blake Escarpment, off the southeastern United States. At this site others had recounted them only from the author's tables. (The failed test at four other sites [was rebuilt from sound](../theories/failed/shared-course-elsewhere.md) by @YevgeniyMovsesov.) We made new tracks from the sound with our own program, and gave the forecast a harder opponent.

- **Whales that hunt at the same time still go the same way.** Our tracks give **+0.29** (0.17 to 0.43), the published ones +0.33, and +0.21 on the same 26 days. Here 1 is always the same way and 0 is no relation. So the finding is not a product of the author's programs.
- **We could not show that it is more than a habit of the place at that hour.** Whales of *other* days, 3 to 15 days away but at the same hour, are nearly as alike: +0.20 beside +0.25. This test misses a true finding about half the time, so it stays **undecided**.
- **Whales heard 12 to 90 minutes earlier still foretell the next one** (which may be the same whale again), also when each stay of the recorder is compared with its own average: 13% less squared error for course and 17% for pace. **For depth this is weakened: 8.9% is left of 18.4%, less than half of the gain, and with a fairer interval even that is not sure.** The verdict is not robust: other versions of the tracks or of the days give "undecided" or "stands", with 8.5 to 9.9% left each time. This page first said 10%, which stood by a hair. Then one recorder was found to [have tilted](#one-recorder-had-tilted).
- **"Gone after three days" is shown for course only.** For depth, pace and going up or down the published calculation gives about zero for distant days whether or not anything is left.

Nothing here says that whales listen to each other. Owner @solucas1, with Claude Code agents. [#2725](https://github.com/DenisSergeevitch/whales2human/pull/2725). An audit of [shared course](shared-course.md) and [an hour, not a moment](shared-hour.md) by @abarsegov, who found both and published everything needed to check them. **Same recordings, no new whales, all outcomes known before in their published form.** [Plan](../experiments/accepted-again/plan.md), [two amendments before the score](../experiments/accepted-again/amendment.md). One Claude agent designed it, others carried it out, and a separate Claude agent recounted the main numbers with its own programs and corrected this page before it was published. The widened intervals came later.

## Why these two

We went through the positive findings on the front page. Most had been recounted from the source by other hands, or their rival explanation already stands on the page. Six rest on the tracks from Blake Escarpment, and we found nobody who had scored those tracks again from sound.

## 1. The shared course, from sound

A lander on the seafloor with four hydrophones hears where each click comes from. As a whale swims, its direction drifts. Two whales on the same side that swim the same way drift the same way round, and on opposite sides opposite ways.

We took the 345 recordings of the 2019-2020 season used by the author and wrote a new click finder, direction finder and tracker, without opening the author's. Ours found 1,744 trains of clicks and 2,634 pairs of whales on 26 days. It calibrates itself: more than 99.7% of loud clicks fit one arrangement of hydrophones, in both halves of the season.

| | Our tracks | Published |
| --- | ---: | ---: |
| **Same course, all pairs** | **+0.29 (0.17 to 0.43)** | +0.33 (0.21 to 0.44) |
| Same side | +0.24 (0.15 to 0.37) | +0.33 (0.21 to 0.46) |
| Opposite sides, should be below 0 | -0.60 (-0.86 to -0.08) | -0.38 (-0.67 to -0.09) |
| Pairs, days | 2,634 on 26 | 2,281 on 38 |

The two columns do not cover the same days. About half of the published pairs come from 28 October to 11 November 2019, days outside our sample. **On our 26 days the author's own table gives +0.21.** Day by day the two agree fairly well (rank correlation +0.58 over 14 days with ten or more pairs in both, p .017).

By our amended rule this is **reproduced**. By the plan as first written it would be undecided whatever the score, because the test for the hour was too weak in made-up worlds (it found 65% of true findings where 80% was asked). The amendment gave the two questions separate verdicts. The result holds in both halves of the season (+0.31 and +0.29), without the two heaviest days (+0.28, 0.11 to 0.51) and in all nine variants of the program. Those two days, 26 June and 6 July 2020, carry 48% of the weight. No pair looked like one whale heard twice by an echo at a steady delay. An unsteady echo would escape us.

In 2017-2018 it is +0.56 (0.20 to 0.61), but one day, 10 September 2018, has three quarters of the weight, so alone it proves little.

**Our intervals are too narrow, and widened the main result still holds.** @cheack [showed](https://github.com/DenisSergeevitch/whales2human/pull/2716) that drawing days again gives too narrow intervals when a few days carry the weight. Our 26 days count like 7 equal ones. After the score we widened by that method, in [our own program](../experiments/accepted-again/widen.txt):

| | As planned | Widened |
| --- | ---: | ---: |
| **Shared course, 2019-2020** | +0.29 (0.17 to 0.43) | **(0.10 to 0.49)** |
| The same, days in a row as one | (0.15 to 0.45) | (0.06 to 0.56) |
| Opposite sides, 2019-2020 | -0.60 (-0.86 to -0.08) | (-1.07 to 0.36), not sure |
| Shared course, 2017-2018 | +0.56 (0.20 to 0.61) | (-0.17 to 0.66), not sure |
| Opposite sides, 2017-2018, 7 days worth 2 equal ones | -0.85 (-1.00 to -0.81) | (-1.24 to -0.73) |

So "reproduced" means here: the likeness is above zero and near the published size. How strong it is stays open. In #2716 the published value of the same season, in other units and with distances, just reaches zero when widened (-0.01 to 0.32).

### Is it only the hour?

Perhaps whales there always go one way at a given hour, because of a tide or a habit. So we replaced one whale of each pair by a whale of another day, 3 to 15 days away, at the same hour and in a similar direction. Only 1,294 of the 2,634 pairs have such a stranger.

| One of the two whales is | Score |
| --- | ---: |
| the true partner, same pairs | +0.25 |
| a stranger of the same hour | +0.20 on average, as high as the true one in 15% of draws |

The plan asked for p below .05 and for two stricter tests by days. **All three failed (p .15, .050 and .092, where .05, .025 and .025 were needed): undecided.** One of the nine variants would have passed. If each pair draws its stranger alone, the first reading of the plan, p is .038, but that reading was fooled in 36% of made-up worlds. In made-up worlds with a true shared course this test says "stands" in only 50%, so failing it is no evidence that the hour explains everything.

The published control took strangers from any other day at any hour, and they score about 0 (-0.01 with our tracks). It could not see this rival. The author had looked another way: whales of different days at the same phase of the daily tide (23.93 hours) gave -0.01 in this season and +0.10 (p .01) in 2017-2018, so that daily tides [are not ruled out](../theories/failed/tide-carries-whales.md) there. For depth and pace the clock was tested directly. That test pools all days. Ours asks about days 3 to 15 apart.

> **Later, for a habit that is the same every year: not the main cause.** Laid on one compass, whales of *other years* at the same hour do not go the same way: 0.00 (−0.03 to 0.04) beside +0.23 for two whales of one recording ([page](way-of-the-place.md), 26 December 2026). What our test left undecided, days 3 to 15 apart in 2019-2020, stays undecided. By velocity on the tracks of that page there is no sign of a likeness, +0.02 (−0.16 to 0.30) beside +0.14 for two whales of one recording in that season ([output](../experiments/place-hour/near-days.txt)).

**Our test is close to one comparison of two days.** 26 June and 6 July 2020 carry 71% of its weight, and each is the other's largest source of strangers.

Looked at after the score: the likeness of same-hour strangers within 15 days is itself uncertain (+0.19, -0.18 to +0.30). It is gone for strangers more than 15 days away, so a fixed daily habit of the place is not what we see. It could be chance on few days.

## 2. The forecast from earlier whales, against a harder opponent

The published forecast had to beat "what is usual at the site", one average over three stays of the recorder, two of them at another sampling rate. If one stay reads deeper whales than another, any whale of the same stay "foretells" the next one. We first got the published numbers back exactly, then took out each stay's own average and the hour of the day.

| Less squared error | Published opponent | **Harder opponent** | Part of the gain left |
| --- | ---: | ---: | ---: |
| Course, 865 whales | 13.4% | **13.2% (8.8 to 16.8)** | 99% |
| Depth, 787 whales | 18.2% | **9.6% (1.7 to 19.7)** | 53% |
| Pace, 1,503 whales | 15.4% | **16.6% (9.4 to 25.4)** | 108% |

With the tracks as they were then, all three stand by the plan, which asked for at least half of the gain and for more than whales of wrong days give (p .0005 each). **Depth passes by a hair, and we do not rely on it.** With one recorder's tilt corrected it [no longer passes](#one-recorder-had-tilted). Widened as above, its interval is -1.1 to 23.3% and reaches zero. Course keeps 7.5 to 17.9% and pace 7.0 to 28.5%. When the weeks are drawn again, depth keeps half of its gain in only 55% of draws. Taking the hour out in full, instead of by a fitted weight, leaves 8.4%, less than half.

**What made the opponent harder is the stays' averages. The hour took almost nothing out,** because whales of other days at the same hour say almost nothing here (correlation -0.04 for course, +0.12 for depth, +0.02 for pace). For 32%, 35% and 11% of the whales there were too few others at that hour.

**Nearly all of this is Blake Escarpment.** The two other sites alone give 4.2% (-21.2 to 16.8) for course, -0.2% (-28.1 to 22.5) for depth and 34.5% (19.6 to 46.9) for pace. For depth, each half of the stays alone reaches 0: 17.3% (-3.6 to 32.5) and 6.2% (-1.8 to 13.8). Going up or down had no vote: 4.8% became 4.5% (1.6 to 9.4).

With only those whales too far away to be the same one, course keeps 7.9% (4.6 to 10.4) and pace 7.1% (0.4 to 16.2). **Depth has 1.5% (-0.2 to 4.2) and going up or down -0.7% (-3.8 to 7.8), neither is sure.** Widened, only course stays clear of zero (2.0 to 12.0). This variant had no vote. *Added 27 December 2026 by @abarsegov: the rule for these far whales was ours and let returning whales pass. [What a tested rule gives](../experiments/two-ends/README.md).*

Whether the likeness lasts hours or a few days this test cannot tell.

### One recorder had tilted

After this page was published @abarsegov [found](../experiments/adeon/lander-moved.md) that one recorder at Blake Escarpment, AMAR384, tilted by nine to ten degrees in autumn 2019, @lemonleks found a second tilt of eight degrees on 5 November, and the whales were followed again ([#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)). This section and the next were added in [#3650](https://github.com/DenisSergeevitch/whales2human/pull/3650). Part 1 does not use this recorder. In part 2 it is most of the 2018-2019 season, from which the forecast learns how much weight to give earlier whales. The whales that are foretold come from other recorders and did not change. With the corrected tracks ([output](../experiments/accepted-again/tilt.txt)):

| Less squared error, harder opponent | As above | Corrected tracks |
| --- | ---: | ---: |
| Course | 13.2% | 13.0% (8.8 to 16.5) |
| Depth | 9.6% | **8.9% (0.9 to 19.1)**, widened -1.9 to 22.7% |
| Pace | 16.6% | 17.2% (9.3 to 26.7) |
| Course, only whales too far away to be the same one | 7.9% | 11.1% (5.7 to 14.7) |
| Depth, the same | 1.5% | 2.2% (-2.1 to 9.0) |
| Pace, the same | 7.1% | 7.6% (-0.1 to 18.0) |

*Added 27 December 2026, wording by @solucas1: the three rows on far whales, and the sentence on their pace below, use the same rule that let returning whales pass. With room for the length of a recording and for wrong distances [8, 10 and 92 whales are left](../experiments/two-ends/hour-tables.txt) for course, depth and pace (90 for pace in the count by @solucas1), so these rows do not show that the later whale is another one.*

**For depth the verdict changes from "stands" to "weakened".** The plan asked for at least half of the gain: 53% was left, now it is 48%. The number itself hardly moved. With each stay's own average alone 10.4% would be left, which is 57%. The hour of the day takes off the last 1.5 points, before 1.2, and that brings it below half. So for depth the sentence above, that the hour took almost nothing out, is too strong. It stood on the edge before, and at least half is left in 46% of redraws, before in 55%. Course and pace stand as before, so the sentence in the table of discoveries stands by the plan, which asked that two of the three stand and none fall.

**It depends on how the recorders lay.** @abarsegov ran our program on two more versions of the tracks. We read the outputs and applied the rule to them, but did not follow the whales again ourselves. Both were made before a jump in the bearings of this recorder was put right on 26 December, which moves no depth.

| Depth, harder opponent | Less squared error | Of the gain left | Verdict by the plan |
| --- | ---: | ---: | --- |
| Corrected tracks, one water depth for the site | 8.9% (0.9 to 19.1) | 48% | **weakened** |
| [Shape and lean of the recorders](../experiments/lander-moved/scores/other-shape/again/accepted-again-hour.txt) by @lemonleks | 8.5% (-0.8 to 19.3) | 46% | undecided |
| [Water depth](../experiments/lander-moved/scores/listed-depths/accepted-again-hour.txt) as the archive lists it for each recorder | 9.9% (2.0 to 19.6) | 72% | stands |

The size is 9 or 10% each time, the verdict is a different one each time. In the last row more is left because the published gain is smaller there, 13.7% and not 18.4%. The whales that are foretold are also placed anew there, 746 and not 787. That row puts one recorder 32 m deeper than its neighbour. Measured apart by @GusevV1987 the difference is [5 m (-3 to 14)](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8075951970), and 32 m came up in no draw. The sound itself gives [9 m](../experiments/adeon/lander-moved.md#how-deep-is-the-water), but by that page it can be wrong by 26 m, and which depth is right stays open. We keep "weakened", the verdict with one depth for the site, as the plan had it. Course and pace stand in all three.

**One line of our own rules reads against this.** The [amendment](../experiments/accepted-again/amendment.md), which rules where it differs from the plan, says: "What 'falls' means here, exactly: at most half of the published gain is left". The last line of our [first output](../experiments/accepted-again/hour/score.txt) says the same. By that line alone depth falls (8.9% of 18.4%, half would be 9.2%), and the sentence in the table does not stand. We go by the plan's rule, which the amendment's list of changes leaves alone and which was programmed and tried on made-up worlds before the score: a "fall" needs an interval that lies wholly below zero, or one that includes zero with its upper end below half of the gain. An interval above zero falls only if its upper end is below half and the forecast does not beat partners from wrong days. Here the interval is 0.9 to 19.1%. The program now prints this rule, the first output stays as it was. By the line alone "weakened", which the amendment keeps, could never occur. The forecast beats partners from wrong days in all 2,000 matchings (p .0005). The amendment also warns that "weakened" is no proof that something is left, and widened the interval reaches zero (-1.9 to 22.7%).

Going up or down, also without a vote, gives 3.8% (1.7 to 7.2) where it was 4.5%. For the pace of far whales, which had no vote, the lower end of the interval now lies at zero (-0.1 to 18.0), so it is no longer clear of it.

The rest of part 2, counted again by @abarsegov with our program ([output](../experiments/lander-moved/scores/after/again/accepted-again-hour.txt)), reads as before. For depth each half of the stays alone still reaches 0, 16.7% (-4.7 to 32.2) and 5.5% (-2.2 to 12.9), and so do the two other sites, -0.8% (-28.8 to 22.5).

### Days of other animals

@lemonleks also [listed](https://github.com/DenisSergeevitch/whales2human/pull/2986) the days on which the clicks probably come from dolphins or pilot whales. Neither part knew of them. We left them out of both parts and counted again ([output](../experiments/accepted-again/other_days.txt)). Days the list leaves open stayed in, and so did 62 whales of part 2 on days it does not hold.

- **Part 1.** Four of its 26 days are marked, with 166 of the 2,634 pairs. Without them the shared course is +0.28 (0.14 to 0.42) instead of +0.29 (0.17 to 0.43). Both verdicts stay: it comes back from separate code, and whether it beats strangers of the same hour is undecided. The two halves of the season are now less alike, +0.10 and +0.35 instead of +0.31 and +0.29. The list leaves all 62 days of 2017-2018 open.
- **Part 2.** 182 of 2,436 whales to learn from and 93 of 2,554 whales in the test were heard on marked days. With the corrected tracks and without these days, course gains 13.4% (9.0 to 17.1) and pace 18.4% (9.6 to 29.2). Both stand.
- **Depth goes back over the edge**, 9.2% (2.8 to 18.1). That is 53% of its gain, so by the plan it would "stand" again. Widened, its interval is then clear of zero too (0.8 to 20.8%). This says nothing special about the marked days: leaving out as many days of the same recorders by lot keeps 43 to 65% of the gain, and at least half in 39% of 1,000 tries. We keep "weakened", the verdict on all the days that were planned. **The verdict on depth is not robust.** Its gain is about 9% either way.

## Two sentences we correct

- **"Gone after three days".** Depth, pace and vertical speed had their site average taken out over the whole table. The average likeness of all distant pairs is then about zero, or a little below, whatever the whales do. The table shows just that: [-0.03, -0.01 and -0.02](../experiments/moves-together/range-fix/hour-test.txt), all surely below 0. The row that can tell, three to ten days, exists for two of them and is [wide](../experiments/moves-together/range-fix/cause-test.txt): pace +0.04 (-0.11 to +0.21), depth +0.05 (-0.04 to +0.14). For course no average was taken out, and there the fading is real (-0.01, -0.02 to +0.01).
- **"A tilting lander would move all whales the same way round".** A turning one would. A tilting one moves whales on opposite sides opposite ways, like a shared course. It cannot be the cause by its size: it would have to tilt by about 2 degrees a minute, 10 degrees in the five minutes of a median train.

## How far to trust this

- **Our first tests were too weak, and the rules were changed twice before any score.** Made-up worlds showed that the planned test for the hour was fooled in a third of worlds with a fixed direction, and later that a turning lander could fool it. Both changes make a "yes" harder. The rule that a failed test ends in "undecided" was replaced by separate verdicts for "does it come back" and "is it the hour". In part 2 one requirement was withdrawn as our mistake (wrong days), and one stayed failed: for course a weak true memory is found in 69% of made-up worlds, where 80% was asked. All three runs of the made-up worlds for part 1 are kept: [first](../experiments/accepted-again/course/gate-first.txt), [second](../experiments/accepted-again/course/gate-second.txt), [last](../experiments/accepted-again/course/gate.txt).
- **The new tracks are independent of the author's program, not of the author's choice of recordings.** For the five days with most pairs we also took all other recordings of the day: +0.29 again. On five days drawn by lot these other recordings added no pair.
- **One site.** Of two planned tests at four other sites, the first [did not confirm](../theories/failed/shared-course-elsewhere.md) the shared course and the second [did](shared-course-hatteras.md), mostly off Cape Hatteras. We checked neither.
- "Reproduced" says nothing about the cause. A course tied to the place would come back too.

**What would decide it:** two or three weeks without a pause at one lander, so that every whale has strangers of the same hour on many neighbouring days, with the current measured.

[Programs, outputs and commands](../experiments/README.md#accepted-findings-again). Data: [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorded by the ADEON project of the University of New Hampshire and JASCO and kept by NOAA NCEI.
