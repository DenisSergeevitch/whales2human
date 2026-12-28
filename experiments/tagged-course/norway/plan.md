# Plan: do whales swim the same way without company?

**Scored on 2026-12-27, once: [unclear](../../../theories/current/norway-heading.md#first-use-do-whales-swim-the-same-way-without-company).** The text below is the plan as it was before the score.

Written on 2026-12-27, before we compared the headings of any two whales that wore tags at the same time. Owner @codeproger, with Claude Code. This is the test in the second part of [the page on the headings](../../../theories/current/norway-heading.md). The page describes the data and how we checked them.

## Why

Whales tagged on one day off Dominica tend to point the same way while they hunt ([T-2868](../../../discoveries/tagged-companions-course.md) by @abarsegov, +.57 where +1 is always the same way and 0 is no relation). Of the ten pairs with sound compasses known so far nine are above zero ([output](blind.txt)). Three more pairs have a tag with a broken compass and are not counted ([T-1614](../../../theories/current/tagged-course.md)). The page leaves open why: the same water, the same food or the same group. Part of this can be told apart.

- **If it is the place and the hour** (current, food, the edge of a canyon), whales a few km from each other should swim alike too, without company.
- **If it is company,** they should not.

**This is not a test of T-2868.** T-2868 is about companions. Here we ask whether whales that are not known to be companions swim alike too. Its page says that three new days with two tags and sound compasses that give no more than whales of different days would refute it. Our three days do not count for that: these whales are not known to be companions, and the compasses of 2005 cannot be checked. So no answer here can confirm or refute T-2868. It can only make one explanation of it more or less likely.

Off Norway two or three males at a time, most likely grown ([S160W](../../../SOURCES.md#s160w-norway-2019-paired-tags), Table 1), wore tags a few km apart. [T-401](../../../theories/failed/norway-pair-separation.md) by @antonakulov went through these pairs and found only one with evidence that the two were together, `sw19_241a` and `b`. The minute table of these tags has a mean compass heading, `head_mean` ([S2648R](../../../SOURCES.md#s2648r-norwegian-sound-intervals)). We found no page here that compares it between two whales.

**What to expect.** There are three days, and of one of them we already know something about the ways of the whales. **So only two days are blind: 18 July 2005 and 16 September 2019.** If these whales have nothing in common, **"unclear" is the most likely answer** (55 to 59 of 100 studies). If their score is as high as off Dominica (+.48), we will say "yes" in 72 to 87 of 100, and in 66 to 78 if it is only as far above chance as there (+.42). See [the odds](#how-often-would-this-be-wrong).

## The days

| Day | Tags | What is known of the distance | Minutes that count |
| --- | --- | --- | --- |
| 18 July 2005 (our minutes run from 20:21 to 04:18 on 19 July) | `sw05_199a`, `b`, `c` | when tagged a-b 3.4 km, a-c 2.5, b-c 4.9 ([S378O](../../../SOURCES.md#s378o-male-slow-clicks), p. 3137). No positions after that. Alone whenever seen, but for one time at the surface when a and b were a few hundred metres apart ([S95T](../../../SOURCES.md#s95t-norway-deployment-clocks), p. 124) | a-b 76, a-c 45, b-c 78 |
| 12 September 2019 | `sw19_255b`, `c` | 5.0 km (3.9 to 6.6) | b-c 130 |
| 16 September 2019 | `sw19_259a`, `b` | 4.4 km (3.5 to 5.9) | a-b 169 |
| *Together:* 29 August 2019 | `sw19_241a`, `b` | 3.3 km when tagged ([T-401](../../../theories/failed/norway-pair-separation.md)). Then "diving synchronously" ([S164F](../../../SOURCES.md#s164f-double-deployments), Table 3.8), "closely associated" (the authors' [1_fit_HMM.R](https://osf.io/g698z/), line 29) | a-b 78 |

Distances of 2019 are the median and the range in the minutes that count, from the positions in the table.

**"Not shown to be together" is not "apart".** For 2005 we do not know the distance after tagging. And whales hear each other's clicks over several km. The whales of T-2868 were tagged close to each other. How near they were later is not known either.

**Which days.** All in the table on which two whales without a known fault of the compass wore tags at the same time and were less than 10 km apart in the middle of their common time ([output](blind.txt)), or when tagged if there is nothing else. The tags of 2016 and `sw17_184a` have [no working compass](../../../theories/current/norway-heading.md#which-tags-can-be-used).

**`sw19_255d` has no vote.** It was on a third whale on 12 September. Its depth sensor failed that day, and our [list of known faults](../../../tools/known-faults.csv) says to leave its depths out, but we need them to choose the minutes. It was also only 1.8 km (0.8 to 3.5) from c, so these two may have been company. Its scores are printed.

**A minute counts** if both whales are deeper than 100 m all through it and it is

- at least 30 minutes after the last whale of that day was tagged (on 12 September that is `255d`). A boat goes close to a whale to tag it. The authors begin their own time before the sonar when the ship has taken this boat back (S160W, methods). The 30 minutes are our choice.
- before the first minute on any tag of the day whose `Session` is not `Baseline`: a sonar trial, a pass of the ship without sonar or one of its short test signals ([the names](../../../theories/current/norway-heading.md#the-table)).
- more than an hour after any minute that the table marks for a sonar from elsewhere (`UPAS`) on any tag of the day. **On 18 July 2005 such a sonar was marked until 19:14 UTC, though the table calls it all "Baseline".** So of that day only the time after 20:14 is left (by the clock of the table, [the times in S95T are two hours later](../../../tools/known-faults.csv)). On 12 September such marks cost 45 minutes ([output](blind.txt)).

Each tag has its own minutes, which begin at other seconds. We round them to whole minutes, so two "same" minutes can begin up to 36 s apart (41 s on 1 July 2017). A pair needs 30 minutes that count.

## Score

For each minute we take the cosine of the angle between the two headings: +1 if both whales point the same way, 0 at a right angle, -1 for opposite ways. A minute weighs less the steeper a whale points up or down, by the cosine of its pitch times the cosine of the other's. The score of a pair is the weighted mean over its minutes. Then we take the mean over the pairs of a day, then over the days. This is the formula of T-1614 and T-2868 ([`course.py`](../course.py)) on means of whole minutes.

Off Dominica they had seconds, here we have only minutes. On ten pairs off Dominica, minutes give the published scores within .02. If the minutes of the second whale begin 36 s later, the mean of the ten changes from +.453 to +.448. ([All outputs](blind.txt) of this plan.)

**The headings** are described and checked on [their own page](../../../theories/current/norway-heading.md). What matters here:

- `head_mean` is the circular mean of the 60 seconds that begin at `datetime`. For `255b`, `c` and `259b` 7.5 degrees were added for true north. For `259a` and 2005 we do not know. If all tags of a day were treated alike it cannot change the score. If one was not, the two norths differ by about 7.5 degrees: the score of a pair changes by about 1% (cosine .99), and by .13 at most (sine).
- **The score can see a common course on these tags.** `sw19_250a` and `b` were two tags on *one* whale. They score +.98 on 704 minutes deeper than 100 m, and the same on the 499 of them before any sonar of the ship. With the clock of one moved by 30 to 180 minutes it is +.19.
- `sw19_241b` and `sw19_250a` are in no table with a heading. We read them from the drawings in the [report's Appendix B](../../../SOURCES.md#s300f-norwegian-depth-plots) with [`drawn.py`](drawn.py), pages 197, 258, 260, 263 and 266. On seven pages where the drawing and the table show the *same* tag they agree to 0.9 to 2.6 degrees (median), and 90% of the minutes to 4 to 16 degrees.
- **Of the seven tags that vote, only `sw19_259b` is checked against sightings** (+.72, on the scale of the score, where +1 is a perfect fit). `255b`, `c` and `259a` fit their own track (+.77 to +.92, on 17, 8 and 5 stretches of an hour), which is weaker proof, because the track was made with the help of the heading ([S300F](../../../SOURCES.md#s300f-norwegian-depth-plots), section 2.5). The three of 2005 cannot be checked. So a miss on 18 July 2005 could also be a bad compass.

## Chance

How alike are two whales that have nothing to do with each other? We take whales from the same table that never wore tags at the same time.

- **The tags:** all 34 of the table that have a compass, also those that fit poorly. Each is cut by the rules above, with its own marks and its own time of tagging. `sw19_253c` drops out, because its record begins with a test signal. That leaves 33. `255d` is among them, with the rows before its sensor failed.
- **A made-up day** never has two tags of one date. It has as many whales as the real one, at random shifts of the clock. Each pair gets as many counting minutes, one after another, as the real pair, or fewer if there are not enough, but at least 30. A day is drawn again if a pair has fewer than 30 minutes, or fewer than 10 moved clocks for the [second score](#rule).

We do this 10,000 times with a fixed seed, so the scoring run draws the same limits again. It compares with the limits before rounding. In 95 of 100 made-up studies the mean of three days is below **+.227**.

## Rule

`python3 norway.py score TABLE`, once, after this plan is public. The output goes to `score.txt`.

**The answer for 12 September is partly known,** [see below](#what-we-already-know-of-these-whales). So an answer counts only if it holds with that day *and* without it.

| | Mean of three days | Without 12 September | We say |
| --- | --- | --- | --- |
| **Yes** | above +.227 | and above +.258 | On these days whales that were not known to be together shared their course too. That makes company a weaker reason for the common course off Dominica, and place and hour a stronger one, unless one of the [other reasons](#other-reasons-for-a-yes) explains it. We say "yes" in any case |
| **No** | below +.05 | and below +.05 | We see no common course without company on these days. That fits company as the reason, but does not prove it: these are males, in another sea |
| **Unclear** | all else | | We cannot tell |

- The two limits for yes are the higher of "95 of 100 by chance" and "chance + .15", as in T-2868. Here it is the first. The limit for no lies just above the mean of chance, +.03.
- If the mean of three days is below what 95 of 100 made-up studies reach (-.185), we also say "opposite ways".
- If the mean without 18 July 2005 is not above **+.293**, or the mean without 16 September 2019 not above **+.263** (limits made in the same way), we say that the yes rests on that day.

**"No" needs one thing more.** The two that dived together, `sw19_241a` and `b`, must score above +.227. If they do not, perhaps our score cannot see a common course on these tags at all, and "no" becomes "unclear". They have no other vote, and a yes does not need them. We expect them to pass, because T-401 says that their tracks were parallel. By chance a pair passes in 22%, and the heading of b is read from a drawing. So this checks the tool and is no finding. The two tags on one whale above are the stronger check, but they cannot show that two *whales* that dive together also swim one way here.

**Read only after a yes** (both limits are made like those for yes)**:**

- **The minute or the hours?** Each pair's score less its mean score with the clock of one whale moved by 30 to 180 minutes both ways, in steps of 5 (those that leave 30 minutes, at least 10 of 62 steps, `199a`-`c` has 26). Averaged over pairs, then days. Above **+.149** we say that the minute counts. Else we cannot tell the minute from the hours. In made-up days where one whale follows the slow course of the other (its mean over 21 minutes), with a new angle between them every 50 minutes, a common course of +.30 passes this in 70%, one of +.23 in 53%.
- **How far does it reach?** Three more days have two whales much farther apart at the same time: 1 July 2017 (`182a`, `b`, 16 km, at times only 6), 5 July 2017 (`186a`, `b`, 46 km) and 2 September 2019 (`244a`, `245a`, 18 km). If their mean is above **+.262**, the limit by chance for them, we say that the common course reaches over 15 km. Else we say nothing about it. `sw19_254a` was also on, some 50 km from the whales of 12 September, but its sonar trials came before, so it has no minutes that count.

## How often would this be wrong?

Three days are few, so we give no interval over days. The odds depend on how much the score changes from day to day. The five days off Dominica with sound compasses known so far (T-2868 and [#2659](https://github.com/DenisSergeevitch/whales2human/pull/2659), more tags from the [same files](../../../SOURCES.md#s06-depth-and-posture)) have a mean of .49 and a standard deviation of .16. Five days cannot fix that number. With 95% confidence we can only say that it is below .38. That is our bad case:

| True score | From day to day | yes | unclear | no |
| --- | ---: | ---: | ---: | ---: |
| chance only (+.03) | .16 | **5%** | 59% | 36% |
| chance only (+.03) | .38, bad case | **14%** | 55% | 31% |
| +.30 | .16 | 54% | 44% | **3%** |
| +.30 | .38, bad case | 49% | 43% | **9%** |
| +.42 | .16 | 78% | 21% | **0%** |
| +.42 | .38, bad case | 66% | 30% | **4%** |
| +.48, as off Dominica | .16 | 87% | 13% | **0%** |
| +.48, as off Dominica | .38, bad case | 72% | 26% | **2%** |

The pair that dived together is taken to have the mean of the five days here, .49. The row +.48 is the score of the six pairs off Dominica with sound compasses that were known before T-2868. For those pairs chance alone gave [+.09](../../course-sound/results/sound.txt), here it gives +.03. So whales here would be as far above chance as those already at about +.42.

## Other reasons for a yes

- **One ship near both.** This we cannot exclude. In our minutes of 2019 the research ship followed `255b` and `259b` in boxes of 4 to 6 km (S160W, methods), so the other whale was at times not far from it. In 2005 a sailing boat followed the whales (S95T, p. 122). Two whales on the same side of a ship that swim away from it swim alike.
- **Whale-watching boats in 2005.** Three were once within 100 m of `199a`, which moved away. The authors left out three dives for this (S95T, p. 124). The paper gives no time, so we cannot cut them out.
- **They heard each other,** or were together when nobody looked. Then it is company after all.
- **Dolphins, pilot whales or killer whales.** The table marks them for the two whales in 74 and 44 of our 130 minutes of 12 September, and in 60 and 16 of the 169 of 16 September. We do not cut these out.
- **A favourite way at some time of day.** Whales of the same year on different days, compared at the same hour, give +.02 (64 pairs, already counted). This does not speak about the tide, which comes later every day.

**Printed for information, without a vote:** each pair and day, the scores with `255d`, the clock wrong by 2 and 5 minutes, a p value for the three days, and the score without the mean course of each dive (do they also turn together?).

## What we already know of these whales

**Of their ways**, all that we found in the cruise report (S164F), in the papers on 2005 (S95T, S378O) and in [T-401](../../../theories/failed/norway-pair-separation.md):

| Whales | Known before | Where it stands |
| --- | --- | --- |
| `255b`, `c`, `d` | b went south-southeast, c and d west. That is the whole record with the sonar, our minutes are only the hours before | [T-401](../../../theories/failed/norway-pair-separation.md), read from S164F, Figure 3.12 |
| `241a`, `b` | parallel tracks to the northwest | [T-401](../../../theories/failed/norway-pair-separation.md), read from S164F, Figure 3.5 |
| `244a`, `245a` | their tracks went apart, to about 30 km | [T-401](../../../theories/failed/norway-pair-separation.md), read from S164F, Figure 3.7 |
| `182a`, `b`, `186a`, `b` | a rough direction for each, from the place of tagging to the place where the tag was found. These days have no vote | [T-401](../../../theories/failed/norway-pair-separation.md), point 1 |
| `259a`, `b` | no course in words. The distance is known, 4.8 km when tagged and 3.5 to 5.9 km in our minutes ([output](blind.txt)), and that the tracks are some 2 to 5 km long. A map shows both tracks. We have not opened it | [T-401](../../../theories/failed/norway-pair-separation.md), entry "2019" at the top and point 5. The map: S164F, Figure 3.14 |
| `199a`, `b`, `c` | we found nothing. The one meeting of a and b is told without a course | S95T, p. 124 |

**In which order.** We read T-401 before we chose the cuts and the limit for "no". The question itself, the condition "with and without 12 September" and the check on `241a` and `b` came after that, from a second Claude Code session that works with us. `255d` lost its vote after a review of the first draft, when its way was known. The score, the three days and the way to set the limits for yes are those of the first draft.

- **Of the rest:** depths, clicks, buzzes and positions, on many pages here and by us.
- For a count that we did not publish we saw by how many degrees single whales of 2005 and 2019 changed their own course, one whale at a time.
- The headings of two *whales* that wore tags at the same time we have not compared, only those of two tags on one whale (`250a`, `b`). The program was tried on made-up headings.
- A helper program of a reviewer printed the mean direction of every tag alone over its whole record. The reviewer made no comparison and gave us no value.

**We expect** "unclear" or "no", because on 12 September b went another way than c.

## Added before the score

Written after the plan was public in `850f0eab5c` and before any score. Rule, days and limits stay as they are.

**A second program.** Another agent wrote [`second.py`](second.py) from the text of this plan alone, without seeing our program. It counts the same minutes for every pair. Its limits came out a little lower, +.215 instead of +.227 and +.247 instead of +.258. We found the reason: the plan does not say how a made-up day is laid out. Our program moves whole records against each other, the second one only the part of a record that counts. With whole records (`--whole`) it gives +.228 and +.259. **The limits printed in this plan decide.**

It also found two things that the text leaves out:

- For "the minute or the hours" the limit is chance + .15, which is above the 95 of 100 there.
- A dive, in the score without the mean course of each dive, was not defined. The two programs may differ there. It has no vote.

**The clocks.** The test compares two whales in the same minute, so we asked if their clocks could differ by minutes ([output](clocks.txt), no headings used):

- **18 July 2005:** no. All three tags marked the same pings of one unknown sonar, from 15:11 to 15:21. The first and the last of them lie within 4 seconds of each other. Later drift is not tested for c. (The clock of c was left open in [T-95](../../../theories/failed/shared-foraging.md#relative-clock-check).)
- **12 September 2019:** no. Four test pings of the ship are on both tags. The clock of b is about 12 seconds ahead of c.
- **16 September 2019:** we cannot exclude it. `259b` agrees with the sonar trials of the ship to about a minute. `259a` came off before any sonar. The ship saw this whale twice, once a minute after its tag had left the surface. So its clock may be up to 2.5 minutes slow, or this sighting was written down late.
- **29 August 2019:** no, by clicks that both tags heard ([pressure and time](../../../theories/current/pressure-time.md)).

The score with a clock that is wrong by 2 and 5 minutes is printed.

## Replay

Commands and files are in the [README](README.md) of this folder.

## Thanks

To @antonakulov for T-401, without which we would have taken these whales for companions. To @abarsegov for T-1614, T-2868 and the score, and to @sergey-nechaev, whose reader of the drawings we use for the depth. To the field teams of Andenes 2005 and 3S, and to Alec Burslem, Patrick Miller and Saana Isojunno for the open table (CC BY 4.0).
