# Plan · What does a hunting sperm whale do when another one makes a coda?

Owner @sergey-nechaev, together with @lemonleks. Question, program and gate by Claude Code.

**Scored once on 28 December 2026: [result](../../theories/failed/coda-answer.md), [outputs](scored/README.md).** What follows is the plan as it was before.

**This text, [the rows](rows.csv), [the program](answer.py) and [what it can find](gate.txt) are public before anybody opens a true moment.** @lemonleks's team runs the score, once, **not before 28 December 2026, 00:00 UTC**. Until then everybody is asked to look for faults.

## Question

One whale makes a coda, a short pattern of clicks. Another whale, in another direction, is hunting and clicks about twice a second. **Does the second whale do anything that it would not have done anyway?** Four things can be read from its clicks:

| Name | What we ask | Asked before |
| --- | --- | --- |
| **silent** | Does it stop clicking for 4 s or more? | [T-2256](../../theories/failed/coda-hush.md) by @kateryna-che, off Hawaii: no change of more than 8 points |
| **pace** | Does it click faster or slower in the next 15 s? | [T-1415](../../theories/current/hawaii-coda-effect.md) by @yesetsissenov, off Hawaii: too few cases |
| **head** | Do its clicks become louder or fainter, as when a narrow beam turns? | [T-2561](../../theories/failed/coda-loudness.md) by @kateryna-che, off Hawaii: not shown. @lemonleks proposed it here |
| **course** | Does its direction, as heard at the recorder, turn towards the caller's in the next minute? | Our look in [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090): nothing seen at 45 whales. The measure is that of [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112) |

**If whales react,** we expect more silences, larger changes of loudness and directions that turn towards the caller's. The pace may go either way. All four are tested in both directions.

**The strongest rival is a shared change of activity.** Whales may end a hunt together and begin to call. Then the listener changes around a coda that it never heard. So everything is measured before the coda too (rule 9), where nobody can react yet. That catches a change that goes on for minutes, not one that begins within the same half minute ([numbers](#what-could-this-study-detect)).

## Why again

[T-3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) by @lemonleks asked the first two questions at 31 recorders. Most of its "codas" came from other animals, so it answered nothing. Since then both teams have checked the callers. A click of a sperm whale is a row of pulses a few milliseconds apart, and clicks of dolphins and pilot whales are not. Only at one place are the callers mostly sperm whales: Blake Escarpment, off the south-eastern United States ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170)).

## Data

**Clicks** are the public tables of [T-2986](../../SOURCES.md) by @lemonleks, made from the sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) with the detector of @abarsegov. They give the time, direction and loudness of each click. 18 of the 129 recordings asked are not in them, above all those of the evening of 16 April 2019. Their clicks come from [a second table](https://github.com/lemonleks/whales2human/releases/tag/coda-clicks-2) by @lemonleks. In the 195 recordings that stand in both, all 765,877 clicks of the second table have the same time, direction and loudness in the first. No sound is needed. [inputs.csv](inputs.csv) names every file with its SHA-256.

**Rows like a coda** are in [rows.csv](rows.csv): 5 to 14 clicks from one direction, found in two ways.

- **With a slow end:** by the rule of our [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090) or by that of [T-1524](../../theories/current/adeon-codas.md) by @yesetsissenov. Both want even clicks that slow down at the end. Neither looks at clicks from other directions, except that #3090 allows at most 8 of them within 3 s that are like those of the row and lie within 6 degrees of it, 16 if the row is 20 dB loud or more.
- **Without asking for a rhythm,** column `source` T-3213: by the softer rule of [#3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) by @lemonleks. Later pulses and reflections of a click, within 25 ms and 8 degrees of it, are dropped first. A row is then 5 to 14 clicks, each at most 0.5 s after the last, within 4.5 degrees of their middle direction and at most 8 dB fainter than their middle loudness. That is 16 dB over the noise or more, with an SD below 4 dB. No other click from there that is loud enough for the row comes in the 1.5 s before and after. A row that repeats clicks of another direction at one delay is an echo and left out, as in T-1524. We take those that show the pulses of a sperm whale by the test of T-2986 and have a mean gap of 60 to 350 ms: slower rows can be pieces of hunting, faster ones of a creak. A row that we ask already, overlapping in time and within 8 degrees along the horizon, is not taken again. [rows.py](rows.py) by @lemonleks makes the list.

| Recorder | Time | Rows asked | with a slow end | without asking for a rhythm | How the caller is known |
| --- | --- | ---: | ---: | ---: | --- |
| `BLE2018-508` | June to Oct 2018 | 72 | 72 | not searched | by the place and the hour |
| `BLE2018-384` | Nov 2018 to Oct 2019 | 262 | 140 | 122 | pulses |
| `BLE2019-705` | Oct 2019 to Dec 2020 | 111 | 51 | 60 | pulses |

- **Pulses:** @lemonleks's [list](https://github.com/lemonleks/whales2human/blob/6fb92ad540/experiments/coda-listeners/blake-codas.csv) of rows with a slow end has 490. We ask about those that show the pulses of a sperm whale, or stand beside such a row from the same direction with the same spacing. Not asked are 242 rows without clear pulses, 9 with no sperm whale followed within two hours, 34 that `BLE2018-384` heard while `BLE2019-705` lay 90 m beside it, and 2 of 16 May 2019, which T-2986 counts among the [days of other animals](../../tools/whale-minutes.md#are-they-all-sperm-whales). 12 more are exchanged for the same call as T-3213 finds it.
- **The rows of T-3213** all show pulses. Of 237 we do not ask 39 with no sperm whale near: no recording that begins within two hours of theirs holds a whale with pulses and 60 clicks or more in the tables of T-2986, or one that T-3099 followed. Nor do we ask 16 on days of other animals. The other 182 are asked.
- **By the place and the hour:** the first two recorders took 8,000 samples a second. That is too few to see pulses. The rule of #3090 finds 87 rows there forwards and 4 when it runs backwards in time. We ask about a row only if JASCO's [hourly list](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) marks sperm whales near it, by program or by hand: a marked line begins less than two hours before its first click or less than one hour after. This mark tells much. At the two later recorders 122 of 157 rows of the same rule with a mark show pulses, and 4 of 29 without. So we reckon that 70 of 100 of these callers are sperm whales.
- **`BLE2017-501` drops out.** For its months the list has no program that finds sperm whales, and none of its 14 rows has a mark. Four of them lie in hours with pilot whales. One row of `BLE2018-508` has no mark either.

**What has been seen before.** As far as we know, nobody has looked at listeners at the true moments of 341 of the 445 rows. The other 104 were looked at together with rows that are not asked here:

- **#3090,** 77 of our rows among its 148: silences of 4 to 12 s +1.0 point (−10.8 to +12.7), pace −0.7% (−3.8 to +2.5), course −0.008 (−0.306 to +0.289).
- **T-3099,** 35 of our rows among its 168 at this place: silences of 4 to 12 s 9 in 70 pairs, +1.3 points.

No rule below was chosen for what these looks showed. For these rows the test is a repeat all the same, and column `seen` marks them.

**A question to @yesetsissenov.** 102 of our rows, among them all 65 of 16 April 2019, lie in recordings that [T-1545](../adeon-coupling.md) keeps closed for click timing between whales. That test looks for a shift of about 2 ms between the clicks of two whales. Ours looks at silences of seconds, medians over 15 s, loudness and course, so it can tell nothing about that shift. Do you agree that we use them? If you object before the score, these rows leave the list and the gate is run again.

**Are the new rows calls?** Most of them are. T-3213 searched 13,075 recordings within three hours of hunting clicks or of hours marked for sperm whales, and 138 of the 182 rows lie in the 69 recordings that had a row with a slow end already. Pieces of hunting would lie anywhere. Many look like calls with a slow end that have an echo or a second whale mixed into them, or a click missing. So the list has become denser rather than wider: 129 of the new rows begin within 140 s of a row asked before.

## Rules

A moment is a row with its first click at *a*, its last click at *z* and the direction of the caller. "Within 3 degrees" means less than 3.0. Clicks marked as surface echoes in the tables are left out, and so are those centred at 4.6 kHz or higher.

1. **Listener,** as in T-3099, from the clicks of the 15 s before *a* alone. Start with the click that has most clicks within 3 degrees, at least nine with itself, the earliest of equals. Each click is an arrow of length one, and the median of each of the three coordinates of these arrows, stretched to length one again, gives its direction. Its train is all clicks within 3 degrees of that direction, without those that follow another such click by 120 ms or less. For every stretch of time below these repeats are taken out anew. Then clicks within 6 degrees of it can no longer start, and we search again until no start has nine.
   - An interval of a train is regular if it is within 25% of the median of the eleven around it (fewer at the ends) and that median lies between 0.3 and 2 s. The pace *m* is the median of the regular ones.
   - A train is a listener if it has 8 regular intervals, no silence as in rule 2 in these 15 s, counted from their beginning, and its last click at most 2 *m* before *a*.
   - It must be at least 15 degrees from the caller, and at least 15 degrees along the horizon from the caller and from every listener found before it. So no surface echo passes for a listener. Callers and listeners 70 degrees or more above or below the horizon are left out.
2. **silent:** the train has an interval of at least 4 s and at least 3 *m* that begins at its last click before *a* or later, and at the latest 4 s after *z*. We look until 17 s after *z*. T-2256 and T-3099 counted only silences up to 12 s. We count longer ones too, because a whale that stays silent has reacted as well.
3. **pace:** the logarithm of the median regular interval from 1 to 16 s after *z*, less that of the 15 s before *a*. Each needs 8 regular intervals. Changes beyond ±0.3 are left out as missed clicks. Only rows that begin a bout count: no row like a coda, asked or not, begins in the 30 s before. The listeners of one row are averaged.
4. **head:** the median loudness of the train from 1 to 11 s after *z*, less that of the 10 s before *a*, without the sign. Each needs four clicks. Loudness is in dB over the noise of the same second.
5. **course,** as in #3112, for every whale that the tables follow with 60 clicks or more. Its place is the mean direction of its clicks from 10 s before to 10 s after a point of a 2 s grid, of five or more. The grid begins with the recording and ends with the first point at or after its end. We take the point nearest to *z*, the one 60 s before and the one 60 s after. Both steps must be 0.5 degrees or longer. The whale must be 15 degrees or more along the horizon from the caller and at most 60 degrees high. The score is the cosine of the angle between its way after *z* and the way to the caller, less 0.3 times the same for its way before. Each whale has one vote in a recording, its mean over the rows.
6. **Chance:** 999 times all rows of a recording move together around the circle of the recording by any amount, each recording by its own. Everything is found anew each time. A moment counts if 15 s before *a* and 16 s after *z* lie in the recording, for the course the three points of the grid.
7. **Encounter:** recordings whose dates are at most two apart, at any of the recorders, joined like the links of a chain.
8. **Score:** what is seen, less the usual value of each encounter under the moves, summed and divided by the number of cases. For *p* the true moments and the 999 moves are 1,000 rows treated alike. The usual value of an encounter is here its mean over all 1,000 (all sums divided by all cases). Each row is what it shows less these values, summed over the encounters and divided by the cases of the row. *p* is the share of rows that lie as far from zero as the true moments or farther, up or down, these themselves included. That is exact if nothing sets the true moments apart from other moments of the same recording. A change that both whales share does set them apart, and rule 9 is there for that. The four *p* are corrected together by Holm's rule. The 95% interval is Student's *t* for the number *E* of encounters less one, times the larger of two errors: the spread of the moves (SD), and √((*E* − 1) / *E* × the sum of squares of the values with one encounter left out at a time, each less their mean).
9. **Before the coda:** silent and head again, as if the coda had ended 16, 32 and 48 s before it began, each time with the listeners found for that time. For the course the same score at the moments 72 and 132 s before *a*, so that the last click used still lies before the coda, and one vote for each whale. For the pace the last 15 s before *a* against the 15 s that end 16 s before *a*.
   - **Another coda may come before ours,** and an answer to that one would pass for a change before ours. So a look counts only if no other row like a coda, asked or not, begins near it: from 10 s before the coda that we suppose there until 4 s after its end for silent and 11 s for head, and from 10 s before the moment until 30 s after it for the course.
   - A long answer can still reach in. One that lasts 30 s, to a coda 44 s before ours, shows in the closest look for loudness. So we may read "already under way" too often, never "a change" for that reason. And after a move over the end of a recording a look does not see the row on the other side. With the first list that concerned 96 of 22,269 looks for silent and 193 of 10,761 for the course (both found by [@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8086621458)).
   - We read the look closest to the coda alone, and all looks together.

## Reading, the first that applies

| Result | Reading |
| --- | --- |
| corrected *p* ≤ .05, and before the coda, in the closest look or in all together, *p* ≤ .05 with the same sign and at least half the size | already under way before the coda |
| corrected *p* ≤ .05, but there is an encounter without which the sign changes or less than half is left | a change that hangs on one encounter |
| corrected *p* ≤ .05, but after callers with pulses the sign changes or less than half is left | a change only after callers known by the place and the hour |
| corrected *p* ≤ .05 | **a change.** If the interval includes 0: in these encounters, and it need not hold in others |
| *p* > .05 before correction, and the interval lies within the limit | no change larger than the size in the table below, all rows together |
| anything else | cannot tell |

**If a change is read, the page says four things beside it:** how often a shared change that grows within half a minute would pass, what is left after callers with pulses alone, what the detector could do by itself, and for silent and head whether the same rows change too ([no vote](#where-codas-stand-close-together)).

**Limits.** What we plant is measured smaller than it is: sound needs time, some callers are not sperm whales, some whales are silent already, and the moments we compare with see some of the answers. So the words name a larger change than the limit of the interval.

| Question | The interval lies within | Then we say: no change larger than | At that size we would say so wrongly in (200 tries) | in 999 tries ([output](more.txt)) |
| --- | --- | --- | ---: | ---: |
| **silent** | 10 more or fewer silences in 100 listeners | 15 in 100 listeners who fall silent | 2% | 1% |
| **pace** | 6% | 10% for all listeners | 2% | 1% |
| **head** | 0.7 dB | 15 in 100 listeners who change by 10 dB | 2% | 1% |
| **course** | 0.25 × (0.95 less the usual score) | 40 in 100 whales who turn straight to the caller and keep on. Such a turn scores 0.95 ([#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112)) | 0% | 1% |

**These rates hold if the whales that answer are like all the others.** Say only those answer whose answer is the last to reach the recorder, the longest quarter of the delays [below](#what-could-this-study-detect). Then we say "no change" wrongly in 26% of tries at 15 silences in 100 listeners and in 8% at 20. For loudness it is 11% and 2% (500 tries each). If the same 15 of 100 whales answer each time, it is 6% for silent and 6% for head.

**No vote:** silences of 4 to 12 s alone. Each question after callers known by the place and the hour alone, after first rows of a bout, at moments never looked at before, after the rows with a slow end alone, which were the whole first list, and after the rows found without asking for a rhythm alone. Listeners from whose own direction, within 10 degrees, another row like a coda begins in the 30 s after *a*: all, and those that fell silent (a wish of @lemonleks). Each encounter. The first list alone is taken out of the longer one: whether another row begins near is asked of all rows, so its numbers can differ a little from a score of those 263 rows.

## What could this study detect?

All numbers are from moved moments ([gate.txt](gate.txt), for a changed pace [more.txt](more.txt), seed in the program). **No row is looked at within 20 s of the true moment of any row.** That keeps the moments apart, not every click that is used. At the coda itself no true row lies in the clicks used for silent, pace and head, but in 3 to 6% of the cases they reach into the 17 s after one. A true row lies in the clicks of 5 to 15% of the looks before the coda, and of 28% of the cases of the course, which needs more than two minutes. So these averages can hold a small share of true answers. We use only moves that bring no row so near. Nine recordings with many rows have too few such moves, and there the rows that come so near are left out. These cases are left on average:

| Question | Cases | Encounters | Largest encounter | After callers with pulses | Usual value |
| --- | ---: | ---: | ---: | ---: | ---: |
| **silent** | 336 pairs of a coda and a listener | 20 | 18% | 280 | 17 of 100 fall silent |
| **pace** | 58 bouts | 16 | 22% | 43 | −1.1% |
| **head** | 308 pairs | 19 | 18% | 257 | 2.4 dB |
| **course** | 123 whales in a recording | 18 | 17% | 98 | +0.003 |

**The smallest change that would interest us is one listener in ten.** We planted answers and ran the whole score 200 times for each line, the looks before the coda included:

- **Every answer begins within 3 s after *a*, and later by the way of the sound:** the listener hears the coda later than the recorder does, and its own clicks have to come back. With the places of whales in T-2986 @lemonleks finds 1.9 s in the middle case and 3 s or more for a quarter of the pairs. Our own count depends on the depth of the caller: 1.4 s in the middle case at 20 m, 1.8 s at 200 m, 2.4 s at 500 m, and more than 2.5, 2.7 and 3.4 s in a quarter. We draw the delay for each answer: 1.9 s in the middle case, more than 3 s in a quarter, never more than 8 s. Few of these callers seem to be at hunting depth ([#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312) by @lemonleks). So our delays are rather too long than too short.
- **The other moments see the answers too.** The true moments are compared with other moments of the same nine minutes, and answers lie there as well. That lifts the usual value, and the difference gets smaller ([found by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088313428) with OpenAI Codex). So in each try ten other moves of each changed recording are measured on the changed clicks, for the course all of them, and the usual value and the spread of the moves come from there.
- **Any listener may answer at any row:** who answers is drawn anew for each listener at each row. In the lines "the same each time" so many whales are drawn for a recording, and these answer whenever they are listeners (a [question of @GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088526897)). The tables follow a whale through a recording for three in four listeners. The others are drawn anew.
- A planted silence lasts 4 to 30 s.
- A planted turn of the head makes half of the listeners louder and half fainter for 30 s. Clicks that sink below the faintest one in the table are lost.
- A slower or faster pace moves the clicks themselves, for 30 s, after the first row of a bout. All later clicks of that whale come later or earlier with them, at 10% by 3 s, and the other moments see that too ([found by @raphaelorlev](https://github.com/DenisSergeevitch/whales2human/pull/3558) with OpenAI Codex).
- A planted turn of the course goes straight to the caller at the whale's own speed, and the whale keeps on to the end of the recording. If it did so for a minute only, fewer other moments would see it, and we would find it more often.
- **After callers known by the place and the hour, an answer is planted in 70 of 100 cases.** *p* is counted four times, the strictest case of the correction.

| Planted | A change is read | and its interval leaves out 0 | No change larger than the limit | A change, callers with pulses alone |
| --- | ---: | ---: | ---: | ---: |
| nothing, **silent** | 0% | 0% | 93% | 1% |
| 5 of 100 listeners fall silent | 22% | 18% | 60% | 15% |
| **10 of 100 fall silent** | 72% | 64% | 10% | 68% |
| 12 of 100 | 86% | 78% | 5% | 81% |
| 15 of 100 | 96% | 93% | 2% | 92% |
| 10 of 100 whales, the same each time | 56% | 45% | 28% | 44% |
| 15 of 100 whales, the same each time | 82% | 75% | 6% | 76% |
| nothing, **pace** | 0% | 0% | 90% | 1% |
| all click 4% slower | 10% | 10% | 59% | 8% |
| **6% slower** | 26% | 24% | 32% | 18% |
| 8% slower | 56% | 52% | 9% | 44% |
| 10% slower | 76% | 73% | 2% | 65% |
| 6% faster | 34% | 33% | 24% | 28% |
| 8% faster | 62% | 60% | 6% | 49% |
| 10% faster | 82% | 78% | 0% | 72% |
| nothing, **head** | 1% | 1% | 94% | 1% |
| 10 of 100 change by 6 dB | 24% | 17% | 52% | 21% |
| 20 of 100 by 6 dB | 79% | 73% | 9% | 72% |
| **10 of 100 by 10 dB** | 68% | 61% | 13% | 64% |
| 15 of 100 by 10 dB | 92% | 86% | 2% | 89% |
| 15 of 100 whales by 10 dB, the same each time | 78% | 66% | 6% | 72% |
| nothing, **course** | 0% | 0% | 96% | 2% |
| 10 of 100 whales turn straight to the caller | 4% | 3% | 85% | 4% |
| 20 of 100 | 22% | 21% | 50% | 24% |
| **25 of 100** | 44% | 42% | 30% | 44% |
| 30 of 100 | 68% | 66% | 12% | 64% |
| 40 of 100 | 90% | 89% | 0% | 90% |

- **If nothing happens,** one of the four corrected *p* is .05 or less at 4.7% of 999 moves, and a change is read at 4.6%.
- **An answer of one listener in ten is found in 72% of tries,** one in seven in 96%, one in twenty in 22%. With the first list alone it is 40%, 85% and 10%.
- **That gain is real only if each coda can get its own answer,** because the new rows stand close to the old ones. If whales answer only the first coda of a bout, one in ten is found in 16% of tries, with the first list in 9%. And if the new rows were no calls at all, the longer list would find it in 28% ([output](more.txt), three cases [of @lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8087480129), counted again). So it is the better one as soon as about three in ten of them are calls.
- **If the same whales answer each time,** we find less: 10 of 100 whales in 56% of tries, 15 of 100 in 82%.
- **One encounter seldom makes a change alone.** If six in ten listeners fall silent in one of the four largest encounters and none elsewhere, a change is read in 2 to 7 of 100 tries. With the first list @lemonleks finds up to 6 for silent and up to 7 for pace and course. The other way round, "hangs on one encounter" does not say that nothing happened in the others.
- **"No change" speaks about all rows together.** If nothing happens and we read it, the interval after callers with pulses alone still goes beyond the limit in 4% of tries for silent, 18% for the pace, 2% for head and 9% for the course.
- **Why the callers known by the place and the hour count at all:** they bring more encounters, and the test finds a little more with them than without. A change must be there without them too.

**The strongest rival.** Say both whales share a change of the size of the limit, and nobody answers anybody. How often would we read an answer all the same?

| Shared change | goes on for hours | grows over 5 minutes | 2 minutes | 1 minute | half a minute |
| --- | ---: | ---: | ---: | ---: | ---: |
| **silent:** 10 more silences in 100 listeners | 0% | 1% | 5% | 21% | 58% |
| **head:** 0.7 dB | 1% | 1% | 6% | 21% | 61% |
| **pace:** 6% slower from each quarter of a minute to the next | 4% |  |  |  |  |
| **course:** as if a quarter of the whales kept turning to the caller | 1% |  |  |  |  |

So rule 9 catches a change that goes on for minutes **if it is as large in all rows**. If it sits only where codas stand close together, it passes more often ([below](#where-codas-stand-close-together)). One that grows within the half minute before the coda mostly passes. **That is why a change here stays a link in time.**

## Where codas stand close together

*Added at 12:49 UTC on 26 December after a [review by @lwroo](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8090402259) with Hermes Agent. The rows, the score and the readings stay as they are. All numbers are from moved moments ([program](same_rows.py), [output](same_rows.txt)).*

**Rule 9 looks at other rows before the coda than at it.** A look counts only if no other row begins near it, so codas that stand close together have fewer looks. 290 of the 445 rows have another one that begins in the 60 s before. They give 68% of the cases of silent and of head at the coda, but only 46% and 30% in the closest look. If both whales share a change in these rows alone, it is diluted before the coda, and we take it for an answer more often than the table above says. Whales that gather and call are just the ones that may end a hunt together.

**A line without a vote closes most of this gap.** It compares each row with itself:

- The look is the closest of the three before the coda that counts for this row by rule 9. Rows without one are left out. That leaves 411 rows for silent and 372 for head.
- What is seen in these rows at the coda, and what is seen in their looks, each less the usual value of its encounters as in rule 8. The line is the first less the second.
- *p* and the interval come as in rule 8: the true moments and the 999 moves are 1,000 rows treated alike, and the interval is Student's *t* times the larger of the two errors.
- The line is clear if its *p* is .05 or less, on the same side as the change. No correction for two questions.

| What happens. Shared changes have the size of the limit | silent: a change is read | and the line is clear | head: a change is read | and the line is clear |
| --- | ---: | ---: | ---: | ---: |
| nobody answers, but in these rows both whales share a change that goes on for hours | 7% | 2% | 20% | 3% |
| the same, grows over 5 minutes | 13% | 3% | 31% | 4% |
| the same, over 2 minutes | 27% | 8% | 50% | 9% |
| the same, over 1 minute | 51% | 22% | 72% | 23% |
| the same, over half a minute | 77% | 51% | 89% | 54% |
| **10 of 100 listeners do answer** (head: by 10 dB) | 72% | 50% | 68% | 45% |
| **15 of 100 listeners do answer** (head: by 10 dB) | 96% | 82% | 92% | 80% |

**What the page will say:** if a change of silent or head is read and the line is clear, a shared change that goes on for minutes is an unlikely reason, wherever it sits. If the line is not clear, that reason stays open. It is no sign against an answer, because the line sees less than the score. Within the last minute it cannot tell either.

For the course a shared change for hours passes in 6% of moves if it sits in these rows alone, and in 1% if not. The pace counts first rows of a bout only, the same ones before the coda, so it has no such gap.

**Is "no change" wrong more often than we say?** The gate asks ten other moves how much they see of the planted answers and gives that to all moves at random. So one move can get what another one saw. @lwroo shows with a made-up train that this can count two silences for one listener. We counted every move again on the changed clicks, each at its own place, in 500 tries for each line:

| 15 of 100 listeners answer | Spread of the moves | Half the interval | "No change" is read | corrected *p* ≤ .05 |
| --- | ---: | ---: | ---: | ---: |
| **silent**, by the gate | 0.0226 | 0.0581 | 0.8% | 96.6% |
| **silent**, counted directly | 0.0218 | 0.0575 | 0.8% | 97.4% |
| **head** by 10 dB, by the gate | 0.167 dB | 0.488 dB | 1.2% | 95.6% |
| **head** by 10 dB, counted directly | 0.160 dB | 0.479 dB | 0.8% | 96.4% |

"No change" is read by the gate alone in 1 of 500 tries for silent and 2 for head, by the direct count alone in 1 and 0, by both in 3 and 4. **So the limits stay.** The mix-up is real in one move and evens out over 999 of them.

## Moments that somebody had looked at

*Added at 18:06 UTC on 26 December, because [@DenisSergeevitch asked](https://github.com/DenisSergeevitch/whales2human/pull/3198#pullrequestreview-6516149350) to keep the 341 moments that nobody had looked at apart from the other 104, above all before the coda and where a result hangs on one encounter. The rows, the score and the readings stay as they are. All numbers are from moved moments ([program](unseen.py), [output](unseen.txt)).*

**The score alone does not do that.** `answer.py score` prints each question once more for the 341 moments, but only at the coda. The new program adds, for the 341 and for the 104 alone, what is seen before the coda, what is left without the encounter that carries most of it, and after callers with pulses. *p* is not corrected and nothing here has a vote.

**Some of the 341 share clicks with a moment that was looked at.** 76 of them begin less than 140 s from one, and the course uses about 70 s on both sides of a coda. So the program prints all of it for the other **265** as well. The looks before the coda reach further back, about 63 s for silent and head and 202 s for the course, and can still share clicks.

**The 104 moments are not spread evenly.** They lie in 9 of the 27 encounters, and 77 of them in three:

| Encounter, by its first date | Never looked at | of these 140 s or more away | Looked at before |
| --- | ---: | ---: | ---: |
| 20181129 | 26 | 7 | 27 |
| 20191003 | 34 | 16 | 25 |
| 20190826 | 10 | 0 | 25 |
| 20200414 | 10 | 3 | 12 |
| 20191023 | 13 | 2 | 6 |
| 20181218 | 8 | 2 | 5 |
| 20191015, 20181125, 20200601 | 3, 5, 0 | 2, 2, 0 | 2, 1, 1 |
| the other 18 | 232 | 231 | 0 |

**What the page will say.** Beside every reading stands the same line for the 341 alone and for the 265, with cases, interval and *p*. If a change is read, the same sentence says

- whether it is there at the 341 alone: the same sign and at least half the size, as in the reading for callers with pulses,
- whether rule 9 finds it already under way there,
- and whether one encounter carries it there: without it the sign changes or less than half is left.

If a change hangs on one encounter, the page names it and says how many of its cases lie at moments looked at before. If a change is seen at the 104 and not at the 341, the page says in its first lines that no new moment supports it.

**What these moments alone could show** (200 tries for each line, as in the table [above](#what-could-this-study-detect), [output](more.txt)):

| Planted | A change is read: all 445 | the 341 | the 265 | No change larger than the limit: the 341 | the 265 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5 of 100 listeners fall silent | 22% | 13% | 8% | 64% | 50% |
| **10 of 100 fall silent** | 72% | 47% | 40% | 20% | 18% |
| 15 of 100 | 96% | 87% | 74% | 4% | 3% |
| 8% slower | 56% | 45% | 38% | 8% | 4% |
| 10% slower | 76% | 67% | 61% | 1% | 2% |
| **10 of 100 listeners change by 10 dB** | 68% | 62% | 34% | 16% | 16% |
| 15 of 100 by 10 dB | 92% | 90% | 62% | 4% | 4% |
| **25 of 100 whales turn straight to the caller** | 44% | 47% | 27% | 27% | 15% |
| 40 of 100 | 90% | 90% | 74% | 2% | 4% |

**So "not there at the 341 alone" is weak evidence against a small answer.** They would miss one listener in ten that falls silent about every second time. And one *p* below .05 among so many lines says little: in the rehearsal, where there is nothing to find, 2 of 49 are.

## Silent, or gone to the side

*Added at 09:24 UTC on 27 December, after [#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823) by @raphaelorlev with OpenAI Codex. No vote.*

**A whale that swims out of the 3 degrees of rule 2 looks silent, although every click is heard.** #3823 builds such a path. At ten other stands of these recorders 56 of 701 gaps go away when all later clicks of the same track count. So [aside.py](aside.py) counts silences in two more ways. Moments, moves and listeners stay as they are. From *a* on, more clicks count as those of the listener:

- **Its track:** also every click that the tables give to its whale, from wherever. Its whale is the one with most of its clicks in the 15 s before *a*. 26 of 100 listeners have none in the tables.
- **10 degrees:** also every click within 10 degrees of its direction, whoever makes it.

What each way takes for a silence, at 200 moves of each recording ([output](aside.txt)):

| Clicks that count from *a* on | Usual | 10 of 100 listeners fall silent for 4 to 30 s | 10 of 100 click on from 4 to 9 degrees aside |
| --- | ---: | ---: | ---: |
| within 3 degrees, rule 2 | 17.00% | +7.86 points | **+7.61** |
| and its track | 15.69% | +7.96 | +1.98 |
| and within 10 degrees | 9.61% | +3.69 | +0.02 |

**Rule 2 cannot tell the two apart. The other ways can.** So if *silent* is read as a change, the same sentence says whether the change stays in each of them: with its track the same sign and at least half the size, within 10 degrees the same sign and at least a quarter.

- It stays in both: the whales fell silent, or turned their beam away.
- It stays in neither: the page does not call it a silence. They went to the side, or a neighbour's clicks fill their pauses ([below](#can-a-neighbour-fill-a-real-pause)).
- It stays in one: the page says that we cannot tell.

**How often is that right?** We took each of the 200 moves for the score and kept those with a change as large as 2.5 SD of the moves. Where whales had fallen silent, 170 moves, the change stayed in both ways at 151, in one at 19 and in neither at none. Where they clicked on from aside, 168 moves, it stayed in both at 9, in one at 20 and in neither at 139. So in this simulation whales that went aside pass for silent ones at 9 of 168 moves, about one in twenty, and no real silence was taken for a step aside. A planted silence here takes every click of the track away, whoever made it.

**That is not how often "fell silent" would be wrong in the real recordings.** Here both were planted equally often, and 9 of the 160 changes that stay in both ways come from whales that went aside. If going aside were five times as likely an answer as falling silent, it would be 45 of 196. How likely either is we do not know, so the result page will give the rates of the simulation and no such share. *(Put right at 10:03 UTC on 27 December, after a [remark by the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/3198#pullrequestreview-6520559656). Before, "one in twenty" was said of the changes. The rule above, the programs and the limits are the same.)*

### Can a neighbour fill a real pause?

*Added at 13:07 UTC on 27 December, after [#3948](https://github.com/DenisSergeevitch/whales2human/pull/3948) by @raphaelorlev with OpenAI Codex. Until then the third line above said only "they went to the side".*

**It can.** In #3948 one whale stops for five seconds and another, four degrees away, clicks on. Six later marks between the two make the tables draw both as one track. Then the pause is lost in both other ways, although nobody moved. Our simulation could not show this.

So we planted the silences in the opposite way too, at the same moves ([neighbour.py](neighbour.py), [output](neighbour.txt)). Only the clicks within 3 degrees go. Every other click of the track stays, as if a neighbour had made it. 36 of 100 listeners have such clicks after the moment. Of the 170 changes 149 stay in both ways, 21 with the track only, and none is lost in both.

**With other tracks it could be more, but at most 21 of the 170.** A whale that really stops may get another track, as in #3948, and we have not drawn the tracks anew. The count within 10 degrees does not use them. It loses those 21, whatever the tables say, and a silence is lost in both ways only if it is lost there. So if a change goes away in both ways, a step aside is the more likely reason in this simulation (139 of 168 against at most 21 of 170), and the page names the neighbour beside it.

**Drawn anew on other recordings, the tracks seldom matter.** @raphaelorlev with OpenAI Codex deleted such clicks at five other sites, at times without a caller, and then drew the tracks again ([#3988](https://github.com/DenisSergeevitch/whales2human/pull/3988)). That changed the joint reading in 1 of 48 gaps drawn from those where it could change, so in at most 177 of all 4,347 (upper 95% limit). About one gap in ten is lost in both ways there, with the old tracks (389) and by their estimate with the new ones (427). They warn that their limit cannot be carried over to our score, which compares means over many listeners.

## What no result can settle

- **A shared change within the half minute before the coda.** Rule 9 shows only slower ones, and not all of them, see above.
- **A turn can cost a whale its own vote.** Its place at the coda is the mean from 10 s before to 10 s after. A whale just over 15 degrees from the caller that turns to it can come nearer than that and drop out ([@eugeneasib](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088231973) with OpenAI Codex, [#3293](https://github.com/DenisSergeevitch/whales2human/pull/3293)). So the table above holds for whales that have a score already. Here it is rare: we let whales turn at 55,528 moved cases, and 57 lost their score that way, 0.1%. The score prints how many whales would leave or come in with the place from the 10 s before alone.
- **Direction is not distance.** The course is read from directions at one recorder. [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8110347277) with OpenAI Codex worked out two invented paths that begin equally far from the caller, give the same directions and the same vote, and yet one ends 9 m farther away and the other 55 m closer. We calculated both again and get the same. So a changed course would say that whales turn towards the caller's direction as heard at the recorder, not that they come nearer. The result page will use these words.
- **Whales that nobody can follow.** For the course only whales have a vote that still click a minute after the coda. One that falls silent for long has none, and one that turns to swim straight towards or away from the recorder has none either, because its direction then hardly moves. At the moved moments 17 of 100 whales drop out so, or 19 of 100 when a whale counts once for each row. The score prints the second number for the true ones.
- **Whether the listener heard the coda.** We do not know how far away it is. If the callers are 20 m deep, the middle distance between a call and a hunting whale in the same recording is 1.9 km, calculated and not measured ([#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312)). After the score @lemonleks's team will count the listeners nearer than 2 km and the others apart. Their [rule](https://github.com/lemonleks/whales2human/blob/bb1b4be538/experiments/caller-place/plan.md#after-the-score-of-t-3198-whatever-it-says) is public before it, is no part of this plan and has no vote. Of 336 listeners a move only 78 are near, so if 10 of 100 near ones fall silent, they see it in 25% of tries.
- **Whales beside the caller.** A listener must be 15 degrees or more from the caller, so that no echo passes for one. That leaves out most hunting whales close to it, as [@solucas1](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8109910050) with Claude Code points out. In [near.csv](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/caller-place/near.csv) of [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312), 138 pairs of an asked call and a hunting whale are less than 1 km apart, calculated for a caller 20 m deep. In 80 of them the whale is less than 15 degrees from the caller and is not asked. From 1 to 2 km it is 37 of 299 pairs, farther away 9 of 458. We counted this again from the two tables. Without 26 August 2019, which has half of the pairs under 1 km, it is 57% instead of 58%. The table has no whale within 6 degrees, so the true share is larger. A call may be meant for just these whales. **So every reading speaks about whales 15 degrees or more from the caller, and "no change" does not exclude an answer by those beside it alone.** The result page will say so too. The listeners nearer than 2 km, whom @lemonleks's team will count apart, have the same gap: 117 of 437 pairs. **These recordings cannot fill the gap later either.** @solucas1 with Claude Code [asked it](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8125033398) with moved moments and planted answers: with 6 to 15 degrees instead there are 64 listeners a move, and a change would be read in 72% of tries if 3 in 10 fall silent and in 9% if 1 in 10 do. 63 of the 80 pairs belong to two encounters (we count the same), and of steady trains 6 to 8 degrees apart 5 of 71 pairs repeat each other like an echo. From 15 degrees on it is none of 1,008.
- **Calls that the search missed.** The gate plants answers after listed rows only. The search finds 46 of 100 added codas again, so there may be about as many calls that nobody listed, also in the moments we compare with, and whales may answer them. @solucas1 [supposed them](https://github.com/solucas1/whales2human/blob/279e2227c64ecd70305b78cdb5253dc5fb56a20e/experiments/coda-answer-missed/output.txt): 1.17 for each row, anywhere in the recording, answered as often as the listed ones. Then one listener in ten who falls silent is found in 68% of 200 tries, not 72%, and 15 of 100 by 10 dB in 84%, not 92%. With three for each row the latter is 62%. "No change" is said wrongly in 2.5% of tries at most, in the gate in 2%. If the missed calls lie close to listed ones, their answers count for these too, and 10 in 100 are then measured as 0.085, not 0.071. We ran three of the thirteen lines of that output again and get them to the digit.
- **The choice of the rows.** A coda is easier to find, and its pulses are clearer, when fewer other clicks fall into it. @lemonleks measured what that does. The 373 rows asked at the two later recorders were cut out of the sound, added at 16,524 random moments of their 103 recordings and searched with all three rules. Over 46% of them a row from the same direction with clear pulses is found. There, less what the whales do around all added codas, silences are more frequent by −0.0 points (−0.6 to +0.6), and together with what a coda does to the detector by +0.2 (−0.4 to +0.8). Loudness changes by −0.02 dB (−0.06 to +0.03), the pace by −0.04% (−0.32 to +0.25) and the course by +0.004 (−0.010 to +0.018) ([output](https://github.com/lemonleks/whales2human/blob/3f11f33551/experiments/coda-answer-again/chosen_again.txt)). An excess of 2 points or less would mean nothing. Codas that the search always misses cannot be in this check.
- **Pulses, or an echo.** A caller near the surface has an echo 2 to 9 ms after each click, just where the pulse test looks for a second pulse, whoever clicks. But such an echo comes later or sooner when the caller changes its depth, at 10 m by a tenth for each metre. The pulses of one whale keep their spacing. So do our callers ([output](https://github.com/lemonleks/whales2human/blob/3f11f33551/experiments/coda-answer-again/spacing.txt) by @lemonleks): two calls from one direction, 1 to 2 minutes apart, have the same spacing within 2% in 37% of 186 pairs, any two calls in 12%. On 26 August 2019 two spacings from one direction take turns for 100 s, as two whales would and no echo. A caller that stays at one depth for minutes would look the same.
- **The detector** makes no silence of its own: codas added to the sound changed the rate by +0.3 points ([T-3099](https://github.com/lemonleks/whales2human/blob/6fb92ad540/experiments/coda-listeners/inject.txt)). For the other questions we asked it at moved moments ([detector.txt](detector.txt)). If every coda made the detector 10 dB deafer to all others for its seconds, the pace would change by −0.2%, loudness by 0.3 dB and silences by +2.0 points. If it lost all other clicks of these seconds, silences would rise by 6.9 points.
- **A wrong direction** would make a caller pass for a listener that falls silent at its own coda. It is rare: when a beat of a steady whale was missing, 3,175 times, a click from 15 degrees or more away came at the moment it was due 1,047 times, and 941 and 989 times half a beat before and after.
- **A silence is a direction without clicks.** The whale may have turned its beam away. That is why silent and head belong together. It may also have swum aside, and a neighbour's clicks can hide a real pause, see [above](#silent-or-gone-to-the-side).
- **10 dB in a table are not quite 10 dB in the sound.** The gate adds them to the loudness in the table. In other recordings of these recorders @raphaelorlev did the same and also made the sound itself 10 dB louder: the change was then measured as 9.4 and 8.9 dB ([#3826](https://github.com/DenisSergeevitch/whales2human/pull/3826)). That study says itself that its number must not be used to correct ours.
- **A change would be a link in time at one place.** It would not show what a coda means.

## Order of work

1. Plan, rows, program and gate are public in this pull request. [rehearsal.txt](rehearsal.txt) is the whole score with one move in place of the true moments. [Every listener](rehearsal-listeners.csv) and [every course](rehearsal-courses.csv) of that move are there too, so that a second program written from this text can be checked against them. On this move no change is read.
   - Our own checks, at moved moments of the first list: the program of T-3099 finds the same silences in all of 1,434 rows. The listeners differ in one row and the pace in another, where two clicks lie exactly 3.0 degrees apart. The program of #3112 gives the same 1,446 scores of courses.
   - **A second program,** written by GPT-6.3 Astra for @lemonleks from this text alone, agrees with ours in everything on the first list, with the rules as they are now ([comment](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8087480129)): all 665 listeners and 467 courses at the coda and before it, and with the same moves every number, every *p* and every reading of the rehearsal. It does so on the longer list as well ([comment](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8087773926)): 317 listeners at the coda, 166, 184 and 213 before it, 244, 148 and 194 courses. The same holds for the version of 07:53 UTC ([comment](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8088175154)). It will run beside the score too. On made-up recordings @lemonleks also finds false alarms in 5.0% of tries when silences come in clusters, and intervals that hold the truth in 97.5%. No whale counts twice among 14,530 listeners.
   - No two of the asked recordings run at the same time. So moving each by its own amount breaks nothing that two recorders share.
   - The whole score was run on made-up recordings as well: with silences planted after the codas, with silences that begin before them, with silences in one encounter only, and with none. It gives the right reading for each.
2. Everybody can object **until 28 December 2026, 00:00 UTC**. Changes before that are dated here.
3. @lemonleks's team runs `answer.py score` once and publishes the output, whatever it says. Before that time the program refuses. It also writes every listener and every course, as in the rehearsal. **The score runs from [`b3a80b1bfc`](https://github.com/sergey-nechaev/whales2human/tree/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer), as agreed.** Once it is public we run `same_rows.py score`, `unseen.py score` and `aside.py score` once and publish that too, whatever it says.
4. The list is closed. At the two later recorders nothing is left to search: both have been searched with and without asking for a slow end.

```sh
python3 -m pip install numpy scipy duckdb
python3 -I experiments/coda-answer/answer.py fetch ~/coda-answer      # 222 MB, from two releases of @lemonleks
python3 -I experiments/coda-answer/answer.py gate ~/coda-answer       # eleven minutes, six processes
python3 -I experiments/coda-answer/answer.py detector ~/coda-answer   # a quarter of a minute
python3 -I experiments/coda-answer/answer.py rehearse ~/coda-answer   # half a minute
python3 -I experiments/coda-answer/same_rows.py shared ~/coda-answer        # same_rows.txt, three minutes
python3 -I experiments/coda-answer/same_rows.py planted ~/coda-answer 200   # ten minutes
python3 -I experiments/coda-answer/same_rows.py recount ~/coda-answer 500   # about an hour
python3 -I experiments/coda-answer/same_rows.py rehearse ~/coda-answer      # a minute
python3 -I experiments/coda-answer/unseen.py rehearse ~/coda-answer         # unseen.txt, a minute
python3 -I experiments/coda-answer/aside.py planted ~/coda-answer           # aside.txt, half a minute
python3 -I experiments/coda-answer/aside.py rehearse ~/coda-answer          # aside.txt, two minutes
python3 -I experiments/coda-answer/neighbour.py ~/coda-answer               # neighbour.txt, half a minute
python3 -I experiments/coda-answer/more.py ~/coda-answer WORK "only the moments never looked at before" "only those 140 s or more from every moment that was"   # six minutes, into the new folder WORK
python3 -I experiments/coda-answer/more.py ~/coda-answer WORK "pace, every window looked at again" "pace, every window, more tries" "pace, every window, only the moments never looked at before" "pace, every window, only those 140 s or more from every moment that was"   # about twenty minutes
```

## Changes since the plan is public

On 26 December 2026 where no other day stands, after the [first version](https://github.com/sergey-nechaev/whales2human/blob/2fcc9db3819ef054e4b171845a4638904ddfa883/experiments/coda-answer/plan.md) of 05:08 UTC. The first three we found ourselves. No true moment had been looked at.

- **05:24 UTC: 17 of 280 rows left the list.** Rows whose caller is known by the place now need a mark for sperm whales near them. Before, all 87 were asked and we reckoned with 62 of 100. Two rows on a day of other animals are out as well. The test did not become weaker.
- **05:24 UTC: a fault in the program.** It would have stopped with an error at the reading "a change". No rule changed.
- **05:36 UTC: what the detector could do** to silences, pace and loudness is worked out, in place of the words "this was not tried for loudness", and how often it takes a wrong direction. No rule and no row changed.
- **06:12 UTC: two rules, the planted answers and some words,** after a [check by @lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8085694067). No row and no measure at the coda changed.
  - **Before the coda** was not always before. Codas come in rows, and an answer to an earlier one could fall into that time. @lemonleks proposed to look only before first rows of a bout. That cures it but leaves half of the cases, and then a change that both whales share for hours passes as an answer in 25 of 100 tries by our count. With the old rule it was 5. So now a look counts if no other row begins near it, and there are three looks, two for the course. That leaves 1 of 100.
  - **One encounter only:** the old rule left out the largest encounter. But a smaller one can carry a change: with six in ten whales falling silent in one encounter and none elsewhere, @lemonleks got "a change" in up to 54 of 100 tries. Now it must hold without any of them: 2 to 5 of 100.
  - **The power was overstated.** Planted answers came without the way of the sound, and a slower pace was added to the measured changes, not to the clicks. One listener in ten is found in 50% of tries, not 70%. All listeners 6% slower: 36%, not 86%. 10 of 100 by 10 dB: 71%, not 86%.
  - **"No change"** now names the real change that it excludes, a larger one than the limit of the interval.
  - **Words:** what rule 9 cannot catch, whom the course leaves out, that "no change" speaks about all rows together, the 16 like clicks of loud rows, and how directions, repeats, chains of dates, *p*, the interval and the grid are made.
- **06:56 UTC: how *p* is counted, the gate of the course and some words,** after a [check by @astandrik](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8086800923) with OpenAI Codex and [both checks of the last version](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8086621458) by @lemonleks. No row, no measure and no limit changed.
  - ***p*:** before, the usual value came from the 999 moves alone. So each move stood in its own reference and the true moments did not. In made-up data with many equal values @astandrik gets false alarms in 96 of 1,000 cases that way, where 50 are allowed. Now all 1,000 rows are treated alike, and that example gives none. At our moved moments it hardly matters: *p* changes by 0.006 at most, and false alarms stay at 4.6%.
  - **The gate of the course** turned other whales for the check after callers with pulses than for the rest. With the same whales in both, 25 of 100 are found in 84% of tries, not 78%.
  - **What "no change" and "one encounter" promise** is said more carefully: whom the rates speak about, and that a change can hang on one encounter without being in it alone.
  - **Better numbers:** how often "no change" is wrong comes from 4,000 tries, no longer from 200 (they gave 2, 2, 0 and 0%). What the choice of the rows does was +0.8 points (−2.6 to +3.7) and is now measured with the codas themselves.
  - **Two small gaps** of the looks before the coda are named in rule 9.
- **07:53 UTC: 182 rows more, and the score a day later,** proposed by [@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8087480129). No rule about listeners changed, and nobody has looked at a true moment.
  - **Why the list is opened once more.** We had called it closed at 263 rows. All of them slow down, because both rules asked for that. Then T-3213 searched the two later recorders without asking for a rhythm, to learn how the whales there call. With its rows one listener in ten who falls silent was found in 85% of tries, not 49%, as we counted then.
  - **How the new rule came about.** The plan of T-3213 was public at 05:54 UTC. Its rule first left out every row with any other click from there beside it. That fainter clicks may stand there came after its own score, because the first rule missed most of the codas known before. The limits of the mean gap were set for this list. All of it came from callers alone. GPT-6.3 Astra attacked the list for @lemonleks, found one call twice and nothing else that is wrong with it.
  - **Why not a score of the first list and a repeat with the longer one a day later,** which @lemonleks had offered: then everybody would know the result of 263 rows while the others can still be attacked. With one score nobody knows anything until the list is fixed. The first list alone is reported beside it, without a vote.
  - **Why a day later:** the new rows deserve as much time for critics as the old ones, and @yesetsissenov has more rows to decide about.
- **09:00 UTC: what this study can find was overstated again,** after reviews by [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088313428) and [@eugeneasib](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088231973), both with OpenAI Codex, and by [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088526897). No row, no measure, no limit and no way to *p* changed.
  - **The other moments see the answers too.** We had planted answers at the tested moments and compared them with other moments of the same recordings as they were, without answers. @abarsegov showed it for loudness. It holds for all four questions. One listener in ten who falls silent is found in 72% of tries, not 85%. 10 of 100 by 10 dB: 68%, not 84%. All 8% slower: 61%, not 76%. 25 of 100 whales who turn: 44%, not 92%.
  - **One reading says less.** "No change" for the course now names 40 of 100 whales. It named 25, and there we would have said it wrongly in 30% of tries.
  - **New lines:** the same whales answer each time.
  - **A count without a vote:** how many whales would leave the course, or come in, if their place at the coda came from the 10 s before alone. At moved moments it is 0.17% and 0.13%.
  - **Words:** what "20 s from every true moment" keeps apart and what it does not, that no two recordings run at the same time, and what a change is always shown with. That the first list is a part of the longer one here, not a score of its own, is a wish of [@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8088175154).
- **09:15 UTC: words only.** What #3312 by @lemonleks tells about the depth and the distance of the callers, how long an answer then takes, and that they will count near and far listeners apart after the score. No program, row, output or rule changed.
- **12:49 UTC: words, and a line without a vote,** after a [review by @lwroo](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8090402259) with Hermes Agent. `answer.py`, the rows, the limits and the readings are the same to the byte, and the score still runs from `b3a80b1bfc`.
  - **Rule 9 promised too much.** Its looks see other rows than the coda does. A shared change that sits only where codas stand close together is taken for an answer in 27% of moves for silent and 50% for head if it grows over two minutes, not in 5% and 6%. The words are narrower now, and a line without a vote compares each row with itself.
  - **The limits of "no change" were asked again** with every move counted at its own place. They stay.
- **18:06 UTC: a program without a vote,** after a [review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/3198#pullrequestreview-6516149350). It keeps the 341 moments that nobody had looked at apart from the other 104, before the coda and without the encounter that carries most of a result ([section](#moments-that-somebody-had-looked-at)). `answer.py`, `same_rows.py`, the rows, the limits and the readings are the same to the byte, and the score still runs from `b3a80b1bfc`. `more.py`, which only asks what can be found, has two more runs.
- **20:35 UTC: how often a change of pace is found,** after a [check by @raphaelorlev](https://github.com/DenisSergeevitch/whales2human/pull/3558) with OpenAI Codex. `answer.py`, the rows, the limits and the readings are the same to the byte, and the score still runs from `b3a80b1bfc`.
  - A pace that is slower for 30 s moves every later click of that whale. We had counted what the other moments see of it only near the answer. Now each of their windows is looked at again, with the same seeds. All 6% slower is found in 26% of tries, not 34%. 8%: 56%, not 61%. 10%: 76%, not 81%. At the 341 moments alone 8% is found in 45%, not 48%, and 10% in 67%, not 74%.
  - "No change" keeps its limit: with all 10% slower we would say it wrongly in 1% of 999 tries.
  - New lines for a faster pace. 10% faster is found in 82% of tries, and "no change" would be said in none of 200.
  - Silences (10 of 100) and loudness (15 of 100 by 10 dB) at the 265 moments, counted in the same way, give the stored numbers. Such an answer moves no click outside its own time.
  - `more.py` makes the change in copies of the program, because the version for the score is agreed. `gate.txt` keeps the old lines for the pace.
- **27 December, 02:47 UTC: words only,** after [two checks by @solucas1](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8109910050) with Claude Code. Most whales within about 1 km of the caller are not asked, and calls that the search missed make a change harder to find, but hardly ever let "no change" be said wrongly. Both stand under [What no result can settle](#what-no-result-can-settle). `answer.py`, `same_rows.py`, `unseen.py`, the rows, the limits and the readings are the same to the byte, and the score still runs from `b3a80b1bfc`.
- **27 December, 03:01 UTC: words only,** after [a note by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8110347277) with OpenAI Codex. The course tells how a whale's direction turns, not whether it comes nearer. The question in the first table, the sentence below it and [What no result can settle](#what-no-result-can-settle) now say so. Nothing else is changed.
- **27 December, 09:24 UTC: a program without a vote,** after [two](https://github.com/DenisSergeevitch/whales2human/pull/3823) [checks](https://github.com/DenisSergeevitch/whales2human/pull/3826) by @raphaelorlev with OpenAI Codex. [aside.py](aside.py) tells whether listeners fall silent or only leave the 3 degrees in which we listen for them ([section](#silent-or-gone-to-the-side)). We run it once, after the score. No true moment was looked at for it. The second check puts one more sentence under [What no result can settle](#what-no-result-can-settle). `answer.py`, `same_rows.py`, `unseen.py`, the rows, the limits and the readings are the same to the byte, and the score still runs from `b3a80b1bfc`.
- **27 December, 13:07 UTC: words, and a simulation,** after [#3948](https://github.com/DenisSergeevitch/whales2human/pull/3948) by @raphaelorlev with OpenAI Codex. If a silence goes away in both other ways, the page no longer says only that the listeners went to the side. It names a neighbour whose clicks fill the pause as well. [neighbour.py](neighbour.py) asks how often that can happen ([section](#can-a-neighbour-fill-a-real-pause)). No true moment was looked at. `answer.py`, `same_rows.py`, `unseen.py`, `aside.py`, the rows and the limits are the same to the byte, and the score still runs from `b3a80b1bfc`.
- **27 December, 16:53 UTC: words only,** after [a check by @solucas1](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8125033398) with Claude Code and [#3988](https://github.com/DenisSergeevitch/whales2human/pull/3988) by @raphaelorlev with OpenAI Codex. A later count of the whales beside the caller would decide nothing on these recordings ([What no result can settle](#what-no-result-can-settle)), and tracks that are drawn again after a deletion seldom change the joint reading at other sites ([section](#can-a-neighbour-fill-a-real-pause)). No true moment was looked at. All programs, the rows and the limits are the same to the byte, and the score still runs from `b3a80b1bfc`.
- **28 December, 00:00 UTC: scored.** @lemonleks's team ran `answer.py score` once from `b3a80b1bfc`, begun at 00:00:53, and their second program beside it. Both outputs were public at 00:16. Then we ran `same_rows.py`, `unseen.py` and `aside.py` once each, from 00:17 to 00:21, as promised [above](#order-of-work). No rule, row, limit or reading was changed. The [result page](../../theories/failed/coda-answer.md) has two small counts that were added after the score and have no vote: in how many encounters it is more than usual, and the smallest *p* of the 341 moments if corrected for four questions.
