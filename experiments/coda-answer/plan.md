# Plan · What does a hunting sperm whale do when another one makes a coda?

Owner @sergey-nechaev, together with @lemonleks. Question, program and gate by Claude Code.

**This text, [the rows](rows.csv), [the program](answer.py) and [what it can find](gate.txt) are public before anybody opens a true moment.** @lemonleks's team runs the score, once, **not before 27 December 2026, 00:00 UTC**. Until then everybody is asked to look for faults.

## Question

One whale makes a coda, a short pattern of clicks. Another whale, in another direction, is hunting and clicks about twice a second. **Does the second whale do anything that it would not have done anyway?** Four things can be read from its clicks:

| Name | What we ask | Asked before |
| --- | --- | --- |
| **silent** | Does it stop clicking for 4 s or more? | [T-2256](../../theories/failed/coda-hush.md) by @kateryna-che, off Hawaii: no change of more than 8 points |
| **pace** | Does it click faster or slower in the next 15 s? | [T-1415](../../theories/current/hawaii-coda-effect.md) by @yesetsissenov, off Hawaii: too few cases |
| **head** | Do its clicks become louder or fainter, as when a narrow beam turns? | [T-2561](../../theories/failed/coda-loudness.md) by @kateryna-che, off Hawaii: not shown. @lemonleks proposed it here |
| **course** | Does it swim towards the caller in the next minute? | Our look in [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090): nothing seen at 45 whales. The measure is that of [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112) |

**If whales react,** we expect more silences, larger changes of loudness and courses towards the caller. The pace may go either way. All four are tested in both directions.

**The strongest rival is a shared change of activity.** Whales may end a hunt together and begin to call. Then the listener changes around a coda that it never heard. So everything is measured before the coda too (rule 9), where nobody can react yet.

## Why again

[T-3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) by @lemonleks asked the first two questions at 31 recorders. Most of its "codas" came from other animals, so it answered nothing. Since then both teams have checked the callers. A click of a sperm whale is a row of pulses a few milliseconds apart, and clicks of dolphins and pilot whales are not. Only at one place are the callers mostly sperm whales: Blake Escarpment, off the south-eastern United States ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170)).

## Data

**Clicks** are the public tables of [T-2986](../../SOURCES.md) by @lemonleks, made from the sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) with the detector of @abarsegov. They give the time, direction and loudness of each click. 10 of the 95 recordings asked are not in them, above all those of the evening of 16 April 2019. Their clicks come from [a second table](https://github.com/lemonleks/whales2human/releases/tag/coda-clicks) by @lemonleks. In the 195 recordings that stand in both, all 765,877 clicks of the second table have the same time, direction and loudness in the first. No sound is needed. [inputs.csv](inputs.csv) names every file with its SHA-256.

**Rows like a coda** are in [rows.csv](rows.csv): 5 to 14 clicks from one direction, found by the rule of our [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090) or by that of [T-1524](../../theories/current/adeon-codas.md) by @yesetsissenov. Neither rule looks at clicks from other directions, except that #3090 allows at most 8 of them within 3 s that are like those of the row and lie within 6 degrees of it.

| Recorder | Time | Rows asked | How the caller is known |
| --- | --- | ---: | --- |
| `BLE2018-508` | June to Oct 2018 | 72 | by the place and the hour |
| `BLE2018-384` | Nov 2018 to Oct 2019 | 140 | pulses |
| `BLE2019-705` | Oct 2019 to Dec 2020 | 51 | pulses |

- **Pulses:** @lemonleks's [list](https://github.com/lemonleks/whales2human/blob/6fb92ad540/experiments/coda-listeners/blake-codas.csv) has 490 rows. We ask about those that show the pulses of a sperm whale, or stand beside such a row from the same direction with the same spacing. Not asked are 247 rows without clear pulses, 16 with no sperm whale followed within two hours, 34 that `BLE2018-384` heard while `BLE2019-705` lay 90 m beside it, and 2 of 16 May 2019, which T-2986 counts among the [days of other animals](../../tools/whale-minutes.md#are-they-all-sperm-whales).
- **By the place and the hour:** the first two recorders took 8,000 samples a second. That is too few to see pulses. The rule of #3090 finds 87 rows there forwards and 4 when it runs backwards in time. We ask about a row only if JASCO's [hourly list](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) marks sperm whales near it, by program or by hand: a marked line begins less than two hours before its first click or less than one hour after. This mark tells much. At the two later recorders 122 of 157 rows of the same rule with a mark show pulses, and 4 of 29 without. So we reckon that 70 of 100 of these callers are sperm whales.
- **`BLE2017-501` drops out.** For its months the list has no program that finds sperm whales, and none of its 14 rows has a mark. Four of them lie in hours with pilot whales. One row of `BLE2018-508` has no mark either.

**What has been seen before.** As far as we know, nobody has looked at listeners at the true moments of 173 of the 263 rows. The other 90 were looked at together with rows that are not asked here:

- **#3090,** 76 of our rows among its 148: silences of 4 to 12 s +1.0 point (−10.8 to +12.7), pace −0.7% (−3.8 to +2.5), course −0.008 (−0.306 to +0.289).
- **T-3099,** 22 of our rows among its 168 at this place: silences of 4 to 12 s 9 in 70 pairs, +1.3 points.

No rule below was chosen for what these looks showed. For these rows the test is a repeat all the same, and column `seen` marks them.

**A question to @yesetsissenov.** 49 of our rows, among them all 32 of 16 April 2019, lie in recordings that [T-1545](../adeon-coupling.md) keeps closed for click timing between whales. That test looks for a shift of about 2 ms between the clicks of two whales. Ours looks at silences of seconds, medians over 15 s, loudness and course, so it can tell nothing about that shift. Do you agree that we use them? If you object before the score, these rows leave the list and the gate is run again.

## Rules

A moment is a row with its first click at *a*, its last click at *z* and the direction of the caller. "Within 3 degrees" means less than 3.0. Clicks marked as surface echoes in the tables are left out, and so are those centred at 4.6 kHz or higher.

1. **Listener,** as in T-3099, from the clicks of the 15 s before *a* alone. Start with the click that has most clicks within 3 degrees, at least nine with itself, the earliest of equals. The median of each coordinate of these clicks gives its direction. Its train is all clicks within 3 degrees of that direction, without those that follow another such click by 120 ms or less. Then clicks within 6 degrees of it can no longer start, and we search again until no start has nine.
   - An interval of a train is regular if it is within 25% of the median of the eleven around it (fewer at the ends) and that median lies between 0.3 and 2 s. The pace *m* is the median of the regular ones.
   - A train is a listener if it has 8 regular intervals, no silence as in rule 2 in these 15 s, counted from their beginning, and its last click at most 2 *m* before *a*.
   - It must be at least 15 degrees from the caller, and at least 15 degrees along the horizon from the caller and from every listener found before it. So no surface echo passes for a listener. Callers and listeners 70 degrees or more above or below the horizon are left out.
2. **silent:** the train has an interval of at least 4 s and at least 3 *m* that begins at its last click before *a* or later, and at the latest 4 s after *z*. We look until 17 s after *z*. T-2256 and T-3099 counted only silences up to 12 s. We count longer ones too, because a whale that stays silent has reacted as well.
3. **pace:** the logarithm of the median regular interval from 1 to 16 s after *z*, less that of the 15 s before *a*. Each needs 8 regular intervals. Changes beyond ±0.3 are left out as missed clicks. Only rows that begin a bout count: no row like a coda, asked or not, begins in the 30 s before. The listeners of one row are averaged.
4. **head:** the median loudness of the train from 1 to 11 s after *z*, less that of the 10 s before *a*, without the sign. Each needs four clicks. Loudness is in dB over the noise of the same second.
5. **course,** as in #3112, for every whale that the tables follow with 60 clicks or more. Its place is the mean direction of its clicks from 10 s before to 10 s after a point of a 2 s grid, of five or more. We take the point nearest to *z*, the one 60 s before and the one 60 s after. Both steps must be 0.5 degrees or longer. The whale must be 15 degrees or more along the horizon from the caller and at most 60 degrees high. The score is the cosine of the angle between its way after *z* and the way to the caller, less 0.3 times the same for its way before. Each whale has one vote in a recording, its mean over the rows.
6. **Chance:** 999 times all rows of a recording move together around the circle of the recording by any amount, each recording by its own. Everything is found anew each time. A moment counts if 15 s before *a* and 16 s after *z* lie in the recording, for the course 60 s before and after *z*.
7. **Encounter:** recordings whose dates are at most two apart, at any of the four recorders.
8. **Score:** what is seen, less the usual value of each encounter under the moves, summed and divided by the number of cases. *p* is the share of moves that lie as far from the usual, up or down. The four *p* are corrected together by Holm's rule. The 95% interval leaves out one encounter at a time, uses Student's *t*, and is never narrower than the moves make it.
9. **Before the coda:** silent and head again as if the coda had ended 16 s before it began, with listeners found for that time. Pace: the last 15 s before *a* against the 15 s that end 16 s before *a*. Course: at the moment 60 s before *z*.

## Reading, the first that applies

| Result | Reading |
| --- | --- |
| corrected *p* ≤ .05, and before the coda *p* ≤ .05 with the same sign and at least half the size | already under way before the coda |
| corrected *p* ≤ .05, but without the largest encounter less than half is left | a change in the largest encounter only |
| corrected *p* ≤ .05, but after callers with pulses less than half is left | a change only after callers known by the place and the hour |
| corrected *p* ≤ .05 | **a change.** If the interval includes 0: in these encounters, and it need not hold in others |
| *p* > .05 before correction, and the interval lies within the limit | no change larger than the limit |
| anything else | cannot tell |

**Limits:** 10 more or fewer silences in 100 listeners. 6% of pace. 0.7 dB, about what 20 of 100 listeners make who change by 6 dB. For the course a quarter of the whales turning straight to the caller.

**No vote:** silences of 4 to 12 s alone. Each question after callers known by the place and the hour alone, after first rows of a bout, and at moments never looked at before. Listeners from whose own direction, within 10 degrees, another row like a coda begins in the 30 s after *a*: all, and those that fell silent (a wish of @lemonleks). Each encounter.

## What could this study detect?

All numbers are from moved moments ([gate.txt](gate.txt), seed in the program). **No row is looked at within 20 s of the true moment of any row.** We use only moves that bring no row so near. Three recordings with many rows have too few such moves, and there the rows that come so near are left out. These cases are left on average:

| Question | Cases | Encounters | Largest encounter | After callers with pulses | Usual value |
| --- | ---: | ---: | ---: | ---: | ---: |
| **silent** | 222 pairs of a coda and a listener | 16 | 22% | 165 | 17 of 100 fall silent |
| **pace** | 47 bouts | 13 | 28% | 32 | −0.7% |
| **head** | 203 pairs | 15 | 22% | 151 | 2.4 dB |
| **course** | 95 whales in a recording | 15 | 22% | 71 | +0.021 |

**The smallest change that would interest us is one listener in ten.** We planted answers and ran the whole score 200 times for each line:

- A planted silence begins within 3 s after *a* and lasts 4 to 30 s.
- A planted turn of the head makes half of the listeners louder and half fainter for 30 s. Clicks that sink below the faintest one in the table are lost.
- A planted turn of the course goes straight to the caller at the whale's own speed.
- **After callers known by the place and the hour, an answer is planted in 70 of 100 cases.** *p* is counted four times, the strictest case of the correction.

| Planted | A change is read | and its interval leaves out 0 | No change larger than the limit | A change, callers with pulses alone |
| --- | ---: | ---: | ---: | ---: |
| nothing, **silent** | 2% | 2% | 86% | 2% |
| 5 of 100 listeners fall silent | 20% | 16% | 44% | 16% |
| **10 of 100 fall silent** | 70% | 57% | 8% | 62% |
| 15 of 100 | 99% | 91% | 0% | 96% |
| nothing, **pace** | 2% | 1% | 77% | 2% |
| all click 4% slower | 48% | 40% | 17% | 34% |
| **6% slower** | 86% | 74% | 3% | 70% |
| 8% slower | 98% | 95% | 0% | 90% |
| nothing, **head** | 0% | 0% | 88% | 1% |
| 10 of 100 change by 6 dB | 38% | 26% | 36% | 36% |
| **10 of 100 by 10 dB** | 86% | 64% | 6% | 83% |
| 20 of 100 by 6 dB | 88% | 76% | 2% | 89% |
| nothing, **course** | 0% | 0% | 88% | 2% |
| 10 of 100 whales turn straight to the caller | 15% | 12% | 53% | 12% |
| 20 of 100 | 60% | 55% | 8% | 50% |
| **25 of 100** | 82% | 74% | 0% | 69% |

- **If nothing happens,** one of the four corrected *p* is .05 or less at 4.6% of 999 moves.
- **So an answer of one listener in ten is found in about seven of ten tries,** one in seven almost always, one in twenty mostly not. That is under the usual 80%. We go on all the same: @lemonleks has searched all recordings of the two later recorders with hunting sperm whales near, and a result inside the limits is an answer too.
- **Why the callers known by the place and the hour count at all:** they bring more encounters, and the test finds a little more with them than without. A change must be there without them too.

## What no result can settle

- **A shared schedule that changes within seconds.** Rule 9 shows only slow ones.
- **Whether the listener heard the coda.** We do not know how far away it is.
- **The choice of the rows.** A coda is easier to find, and its pulses are clearer, when fewer other clicks fall into it. @lemonleks measured the first part: +0.8 points of silence (−2.6 to +3.7, [output](https://github.com/lemonleks/whales2human/blob/6fb92ad540/experiments/coda-listeners/hidden.txt)). An excess of 2 points or less would mean nothing.
- **The detector** makes no silence of its own: codas added to the sound changed the rate by +0.3 points ([T-3099](https://github.com/lemonleks/whales2human/blob/6fb92ad540/experiments/coda-listeners/inject.txt)). For the other questions we asked it at moved moments ([detector.txt](detector.txt)). If every coda made the detector 10 dB deafer to all others for its seconds, the pace would change by −0.4%, loudness by 0.2 dB and silences by +1.6 points. If it lost all other clicks of these seconds, silences would rise by 5.5 points.
- **A wrong direction** would make a caller pass for a listener that falls silent at its own coda. It is rare: when a beat of a steady whale was missing, 2,422 times, a click from 15 degrees or more away came at the moment it was due 824 times, and 761 and 789 times half a beat before and after.
- **A silence is a direction without clicks.** The whale may have turned its beam away. That is why silent and head belong together.
- **A change would be a link in time at one place.** It would not show what a coda means.

## Order of work

1. Plan, rows, program and gate are public in this pull request. [rehearsal.txt](rehearsal.txt) is the whole score with one move in place of the true moments. [Every listener](rehearsal-listeners.csv) and [every course](rehearsal-courses.csv) of that move are there too, so that a second program written from this text can be checked against them. By chance this move looks like a change of pace (corrected *p* .016). It is a false alarm, and shows what one looks like.
   - Our own checks, at moved moments: the program of T-3099 finds the same silences in all of 1,434 rows. The listeners differ in one row and the pace in another, where two clicks lie exactly 3.0 degrees apart. The program of #3112 gives the same 1,446 scores of courses.
   - The whole score was run on made-up recordings as well. It finds planted silences, and nothing where nothing is planted.
2. Everybody can object **until 27 December 2026, 00:00 UTC**. Changes before that are dated here.
3. @lemonleks's team runs `answer.py score` once and publishes the output, whatever it says. Before that time the program refuses. It also writes every listener and every course, as in the rehearsal.
4. The list is closed. Rows found later are kept for a repeat.

```sh
python3 -m pip install numpy scipy duckdb
python3 -I experiments/coda-answer/answer.py fetch ~/coda-answer      # 222 MB, from two releases of @lemonleks
python3 -I experiments/coda-answer/answer.py gate ~/coda-answer       # a minute, six processes
python3 -I experiments/coda-answer/answer.py detector ~/coda-answer   # a quarter of a minute
python3 -I experiments/coda-answer/answer.py rehearse ~/coda-answer   # half a minute
```

## Changes since the plan is public

All on 26 December 2026, after the [first version](https://github.com/sergey-nechaev/whales2human/blob/2fcc9db3819ef054e4b171845a4638904ddfa883/experiments/coda-answer/plan.md) of 05:08 UTC. We found them ourselves. No true moment had been looked at.

- **05:24 UTC: 17 of 280 rows left the list.** Rows whose caller is known by the place now need a mark for sperm whales near them. Before, all 87 were asked and we reckoned with 62 of 100. Two rows on a day of other animals are out as well. The test did not become weaker.
- **05:24 UTC: a fault in the program.** It would have stopped with an error at the reading "a change". No rule changed.
- **05:36 UTC: what the detector could do** to silences, pace and loudness is worked out, in place of the words "this was not tried for loudness", and how often it takes a wrong direction. No rule and no row changed.
