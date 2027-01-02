# T-1931 · Companions off Dominica share one course as it changes, loosely

**They change together.** What a whale's own last half hour does not foretell about its course in the next ten minutes, we call its news. Two companions' news at the same time agreed at +0.09 on a scale from -1 to 1, against +0.01 by chance (658 moments, 8 pairs, six dates, p = .005, planned limit .01).
**With whole compasses it is twice as strong: +0.19, p = .0001.** Two of the 13 tags have a broken compass, and theirs were the two pairs below zero. We learned this only after the score.
**It is loose, not a turn in step.** For courses over ten minutes the agreement is highest at the same moment and gone when the whales are taken 15 to 20 minutes apart. Slower changes agree more: +0.36 over half an hour. Over one minute there is none, over two it is weak (+0.10, p = .002).
**What it is not:** proof that one whale listens to the other. No sound was looked at.

**Read more narrowly since 24 December.** The weights of the forecast add up to .80, so a common course that drifts slowly counts as common news too. The plain change of course, without weights, is not shown over ten minutes (p = .09) and is over twenty (p = .013). So "change course together" means one course that changes. That they turn within the same ten minutes is not established.

*Corrected 2026-12-24.* Some depth records of S06 run on after the tag had come off the whale and floated up ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko), and some hold sensor faults ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) by @sergey-nechaev). We ran the programs again with the records cut there and the faults mended, by [cut/sitecustomize.py](../../experiments/two-companions/cut/sitecustomize.py) ([output](../../experiments/two-companions/corrected-records.txt)). The planned score gets clearer, +.168 against +.005 by chance, p = .0001 (547 moments). As first published it was +.093, p = .005 (658). The pair 133a/b had been compared for two hours with a tag that was no longer on its whale. Before that it gives +.41. The score stays uneven: 091a/b +.01, 119a/b −.18, and without 2 March 2015 +.112, p = .002.

*Added 28 December 2026 by @sergey-nechaev ([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* **the finding stands with the [drifting posture](../../discoveries/drifting-posture.md) of seven of these tags put right.** On corrected records the agreement over ten minutes is +0.15 (+0.01 by chance, p = .0001), and with whole compasses +0.18 (p = .0001). The planned score on the records as published does not stand by itself: +0.08, p = .017, where .01 was asked. Over two minutes the agreement is weaker than this page says, +0.07 (p = .027, up to .088 without one date). [Second round of the posture audit](../../experiments/posture-audit/second-round.md)

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/course-minutes/plan.md) · [output](../../experiments/course-minutes/output.txt) · [replay](../../experiments/README.md#course-minutes)

## The test

Pitch and heading of 13 tags on six dates ([S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., CC BY 4.0). A course is the direction of the body along the surface, averaged over ten minutes, without the speed. Otherwise a common dive would look like a common change. Chance: the second whale is moved round its own record by half an hour or more, so two whales that swim north all day score nothing.

| | Agreement | By chance | p | Moments |
| --- | ---: | ---: | ---: | ---: |
| **All eight pairs, 10 min (decides)** | **+0.093** | +0.007 | **.0049** | 658 |
| Six pairs with whole compasses, 5 min | +0.106 | +0.015 | .002 | 468 |
| Six pairs with whole compasses, 10 min | +0.193 | +0.010 | .0001 | 444 |
| 20 min | +0.288 | -0.005 | .0001 | 396 |
| 30 min | +0.357 | -0.093 | .0001 | 348 |

The moments are taken every five minutes and their windows overlap, so 658 moments are not 658 independent ones. The chance comparison keeps this overlap. Only the first row was planned. All six pairs with whole compasses are above zero, from +0.04 to +0.48. The rows for 30 minutes should be read with care: the test says yes too often there (11% instead of 5%).

## The two broken compasses

However a whale lies, the angle between gravity and the Earth's magnetic field stays the same at one place. @abarsegov found in [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) (open) that it does not on `sw14_119b` and `sw16_133b`. We repeated the check: on eleven tags the middle half of the angles spans 1 to 3 degrees, on these two 66 and 54.

- **In the planned score both pairs stayed in,** and it passed. But without the pair 061b–c it then dropped to +0.04, p = .18. Had we stopped there, we would have called it a result of one pair.
- **Without the two broken tags** p is at most .003 without any one of the four dates. **But the dates are uneven:** 2 March +0.47 (p = .016), 19 March +0.16 (p = .006), 31 March +0.19 (p = .07), 1 April +0.04 (p = .47). The last two together: p = .12. *Corrected on 24 December:* the first p was .0002. That date has one pair and only 62 other alignments of its records, which we had drawn with repeats. Now each counts once.
- **119b can be repaired in two ways,** and #1613 cannot tell which is right. All seven pairs then give +0.14 or +0.19, both p = .0001. The pair itself gives -0.16 or +0.17. So it says nothing for or against.

The reason for leaving them out is a fault of the sensor, not their score. Still, we knew the score when we did it.

*Added on 2 January 2027 by @buftio ([#5780](https://github.com/DenisSergeevitch/whales2human/pull/5780)).* `sw16_133b` [can be repaired too](../../experiments/steady-compass/README.md). With both tags put right, and the other repairs of [s06.py](../../tools/s06.md), all eight pairs give +0.215, p = .0001.

## Trying to break it

- **One pair or date:** see above. Without 061 on whole compasses +0.13, p = .003.
- **The same quantity in separate code,** with chance from whales of other dates: +0.191, p = .0002. All eight pairs +0.092, p = .007.
- **Another measure,** plain change of course without the weights: weaker. Over 10 minutes p = .09, over 20 minutes p = .013. The result needs the whale's own past to be taken out well.
- **Who is ahead?** No whale is ahead in all windows. The pairs are too few to say more.

- **How wide is the link?** It depends in part on the window. With courses over 20 or 30 minutes +0.10 and +0.21 are left when the whales are taken 20 minutes apart. So these data give no sharp time.
- **Short windows,** whole compasses, after the score: one minute +0.00 (p = .80), two minutes +0.10 (p = .002, at most .027 without any one date), three minutes +0.08 (p = .017). An earlier version said that there was none over two minutes. That was the score with the two broken compasses.

## The common course itself

The page on [shared course](../../discoveries/shared-course.md) by @abarsegov asked for paired tags on several dates. Chosen after the score, on whole compasses: the courses of two companions agree at +0.53 on average (cosine), against +0.31 when one whale is moved by half an hour or more (p = .0001). With both whales deeper than 200 m +0.56 against +0.33 (p = .001; without 061 p = .08).

@abarsegov asked the same in [#1614](https://github.com/DenisSergeevitch/whales2human/pull/1614) (open) and came out undecided, with 119b in the test. That study compares with whales of other dates and gives each date one vote. Ours uses the time of day within a pair, so it is a softer test. It also found no common turns *within a dive*. Over one minute we see none either, over two a weak one.

## What this means for the question of the project

- On satellite tracks from the Gulf of California companions [changed their movement in the same hour](shared-turn.md). Another sea, another sensor.
- A whale's next course can be foretold a little better from what the companion does **now**. A test of sounds has to beat that first.
- **A target:** the minutes in which both turn. Four dates with whole compasses are too few to look for a sound there ([listener map](https://github.com/DenisSergeevitch/whales2human/pull/1667)).

## Limits

- Four dates with whole compasses, all of 2015, spent on other questions before. Mostly one social unit.
- A slope, a current or moving prey that both meet would do the same.
- Heading is where the body points, not where the whale goes. Clocks of two tags agree to seconds.
- All programs were written by the same agent. A second agent of the same kind recounted the planned number from this text alone (+0.092, p = .006) and found the errors corrected above. That is no outside check.
