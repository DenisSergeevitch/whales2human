# Plan: the compass of sw16_133b, and do the two whales of 12 May 2016 turn together?

Written on 2 January 2027 before the score below. @buftio with Claude Code (Claude Opus 5.6).

**Why.** [Compass repair](../../discoveries/compass-repair.md) says of this tag: "We cannot repair it." So many studies leave it out, and 12 May 2016 has no usable pair of courses. The repair here is not blind, and this plan does not make it so. Only the second part is a test.

## The repair, already seen

Each axis of the magnetometer has a wrong offset and a wrong gain, and the offset moves in a straight line with depth. Nine numbers, fitted on the time on the whale for a constant strength of the field. [fit.py](fit.py) fits them and tries to break them. Before this plan we had seen all of its results, and that the repaired course follows that of the companion `sw16_133a` at +.78 in 45 shared minutes below 20 m, against +.57 as stored.

## The test, not yet scored

**Question.** [T-2421](../../theories/current/course-again.md) found that companions share news about their course over ten minutes, on three pairs, and asked for more pairs with whole compasses. Does this pair repeat it?

**Measure, unchanged.** The course over the next ten minutes less what the whale's own last ten and thirty minutes foretell, with T-2421's frozen weights .48 and .32. The score is the agreement of the two whales' news, -1 to 1.

**Data.** [S06](../../SOURCES.md#s06-depth-and-posture), both files with faults, end, posture and offsets repaired by [tools/s06.py](../../tools/s06.md). 133b from 2,343 to 16,260 s, 133a to 22,222 s, clocks 109.24 s apart ([two companions](../../theories/current/course-minutes.md)).

**Chance.** The longer record is moved round itself by half an hour or more. Every move counts once.

**Rule.** p at most .05: **this pair repeats it**. Otherwise: **this pair does not show it**.

**What it can find** ([output](plan-output.txt), sound whales of different dates side by side): 39 moments and 56 other alignments. If the whales share 20% of their news, the size in T-2421, it says yes in 39% of cases, with 40% in 89%, with none in 4%. **So a no would say little.**

**Second, deciding nothing.** Signed turns over 10, 20 and 30 minutes. Over 30 minutes a single pair gives false alarms in 13% of cases, so that line cannot support anything. The same with the compass as stored.

**Seen before.** T-1931 scored this pair with the compass as stored: -.07 on the whole records, +.41 with the records cut where the tags came off. That courses are alike does not decide the news, and the chance here keeps a lasting course.

**What a yes would not show.** That one whale follows the other. Shared prey or one current would do. 133b is presumed young, so it may be a calf beside its mother.
