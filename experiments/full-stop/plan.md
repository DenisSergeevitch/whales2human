# Plan · A quick row slows down and ends. Has the whale finished, or only the row?

30 December 2026, written before we looked at which rows follow the rows of the test recorders · @maksim201242 with Claude Opus 5.6

**In short.** Sperm whales make quick rows of clicks. Some of these rows slow down at the end: a gap of a tenth of a second or more comes, and then at most two more clicks. [W01](../../discoveries/closing.md) forecasts such an end from that gap, and in raw sound from the Gulf of Mexico it was right in 94% of the rows in which it was sure ([T-3250](../../discoveries/own-clicks.md)). Other rows stop at full pace. What does the slow end say? It may be a full stop: the whale has finished calling. Or it may be a comma: only this row is over, and the next one comes. After full stops we should hear fewer rows of the same voice than after ends at full pace. After commas we should hear as many.

## The question

**After a slow end, how much of the further calling is left, compared with an end at full pace?** 1 means all of it: the slow end changes nothing. 0 means nothing: every slow end is a full stop.

We listen for 10 s after the row, because [T-1607](https://github.com/DenisSergeevitch/whales2human/pull/1607) let an exchange of calls end with a silence of 10 s.

**The closest results.** T-1607 asked whether the last call of an exchange is slower than other late calls, on tags off Dominica. It is not. It did not look at the gap inside a call. [T-463](../../theories/failed/w01-listener-start.md) asked whether *another* whale starts sooner after the wide gap. It saw no such thing, in 34 cases. [T-2553](../../theories/failed/w01-focal-listener.md) had 17 cases, too few to say. [T-3086](../../theories/current/who-calls-next.md) told callers apart by voice and asked who calls next after a short and after a long pause, also at the recorders that we use. None of them asks whether the same whale goes on less often after a slow end. We share all encounters with T-3250, and with our own [T-4390](../../theories/current/hunts-in-sound.md), T-5015 and [T-5028](../../theories/current/chirrups.md).

## The rows

The 3,243 rows of T-3250 from the Gulf of Mexico. Each has 9 clicks or more, 30 to 60 ms apart at the start, and is 22 dB over the noise or more. They come from public recordings of the sea floor, 2018 to 2020 ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)). An *encounter* is what the table of T-3250 calls so: rows at one recorder without a long break between them.

| How the row ends | Rows |
| --- | ---: |
| **Slow end:** a gap of .1 s or more comes at the ninth click or later, and at most two clicks after it | **795** |
| **At full pace:** no such gap, and the last gap is less than 1.3 times the middle one of the four before it | **1,274** |
| In between: no such gap, but the row has slowed | 747 |
| It goes on for three clicks or more after the wide gap | 51 |
| Not sure: a click that we did not hear could change the line | 376 |
| Encounters, and those with both slow ends and ends at full pace | 92, 53 |

We compare the first two lines. The next two are shown beside them.

**Why only the Gulf?** For the Pacific T-3250 gave no verdict, because eye and program did not agree there often enough. Only 23 of its 61 encounters have both ends. And in made-up tests of that size, with rows like those of our practice recorder there, every answer was "open", whatever the whales did.

**Only rows that surely ended count.** The program of T-3250 can lose a row in the middle and take the rest for a new one. Then the first half looks like an end at full pace, and the same voice goes on at once. So we leave out a row if another one begins less than .6 s before or after its end, or if the second reader of T-3250, which works by other means, hears three clicks or more after it. The rule is the same for both ends.

**What we read.** The unchanged program of T-3250 reads 672 stretches of four minutes: 550 that hold rows of the first three lines, and 122 beside them where a row lies near the border ([wanted.py](wanted.py)). This time we keep every row of 5 clicks or more, 18 dB over the noise or more, that is no dolphin's and no echo of a louder row ([hear.py](hear.py)). Any of these can be the next row. A row of the table is left out if we do not have the sound of the 10 s before and after it ([near.py](near.py)).

## The same voice

One microphone cannot show who clicks. But whales sound different. A click is a row of pulses, because the sound runs back and forth in the head, and their spacing goes with the size of the head. The echo off the ground goes with the place. So we lay the clicks of a row on top of each other and ask at which delays, up to 13 ms, this average click repeats itself ([voice.py](voice.py)). As in T-3086, every row gets two voices, one from its odd and one from its even clicks. That shows how clear a voice is: in a faint row not even the two are alike.

We do not say of a single row "this is the same whale". We put every row near by on a scale:

- **0, the low mark:** as alike as other whales are.
- **1:** as alike as a row is to itself, odd clicks to even clicks.

The sum is the number of *own rows*. Strangers add about nothing on the whole, because they lie on both sides of 0. A row with an unclear voice counts less.

**We set the low mark in two ways, and the answer has to be the same with both.** One is the likeness of rows that are 100 to 230 s apart in the same stretch. But the same whale may still be among those. The other is the likeness of rows that sound at the same time. Those should be two whales, once echoes are left out. There are fewer of them.

On practice this gave, before the scale is laid on:

| How alike | Gulf | Pacific |
| --- | ---: | ---: |
| First and last clicks of one row | .69 (131 pairs) | .65 (398) |
| Rows 100 to 230 s apart | .14 (697) | .18 (2,945) |
| Rows at the same time | .14 (14) | .28 (76) |

Two whales of one size side by side would be one voice to us. If such a neighbour answered more after one kind of end than after the other, we would take it for the whale itself.

## Every row is its own yardstick

A whale in the middle of a long talk calls again soon, whatever its last row was like. And a loud row with a clear voice is easier to follow than a faint one. So we do not only count the own rows in the 10 s after a row. We hold them against the own rows in the 10 s *before* it. How much the whale was calling, how loud it was and how clear its voice is weighs on both sides alike.

> **What is left** = (after ÷ before, for slow ends) ÷ (after ÷ before, for ends at full pace)
>
> An example: 30 own rows after slow ends and 60 before them, 60 and 60 for ends at full pace. That gives .5 ÷ 1 = .5.

Each of the four numbers is a mean over the encounters, and an encounter has the same weight in all four ([score.py](score.py)). For the 95% range we draw whole encounters by lot, 10,000 times. A few big encounters carry much of the weight, so the arms of the range are made longer, by the rule of [T-2716](https://github.com/DenisSergeevitch/whales2human/pull/2716).

**A longer breath is no full stop.** Suppose a whale only waits longer after a slow end and then goes on. That is a comma, but fewer rows come within 10 s. So we look a second time, from 10 to 20 s after the row. If the range there reaches 1, we do not call it a full stop.

## The answer

| Answer | If the 95% range | In plain words |
| --- | --- | --- |
| **No sign of a full stop** | lies above .5 and reaches 1 or more | the row is over, and we see no sign that the calling is over, too. Fewer than half of the slow ends can be full stops |
| **A full stop, at least half of the time** | lies below .5, and from 10 to 20 s below 1 | after at least half of the slow ends the calling is over for a while |
| **Sometimes a full stop** | lies between .5 and 1, and from 10 to 20 s below 1 | the calling is over more often than after other ends, but after fewer than half of the slow ends |
| **Fewer rows at first** | lies below .5, or between .5 and 1, but from 10 to 20 s it reaches 1 | the whale has finished, or it only waits longer. We cannot tell |
| **Open** | holds .5, or the two low marks give two answers | we cannot tell |

If after half of the slow ends no own row comes for 10 s, about half of the further calling is left. That is why the line is .5.

**Four checks come first.** score.py works out no answer if one of them fails.

1. At least 95% of the rows of the table come out as they stand there: the same start within 2 ms, the same number of clicks, and the same word of W01 (right, wrong, nothing, or not sure). Rows at an edge of the sound do not count here. Rows that come out in another way are left out.
2. The voices work: the first and the last clicks of long rows are alike by .5 or more, and by at least .3 more than either low mark. Each low mark comes from 100 pairs or more.
3. We find the next row equally well after both ends. We lay 1,800 rows into the sound of the test stretches, 900 with each kind of end. After two of three a second row of the same voice comes .6 to 10 s later ([laid.py](laid.py)). What we find of it after slow ends has to be .8 to 1.25 times what we find after ends at full pace. And where there is no second row we may find 15% of it at most. On practice, with 600 laid rows, we found .99 times as much (.87 to 1.10), and 8% where there was no second row. This tells whether we hear equally well, not whether the voices of real whales are steady.
4. The encounters with both kinds of end are worth at least five equal ones.

## What we show beside the answer

It decides nothing.

- own rows after the row and before it, by themselves
- within 3, 5, 20 and 30 s after the row, and against 5, 20 and 30 s before it
- the voices of T-3086 instead of ours
- with the rows whose end is not sure
- against rows that slowed less than W01 asks, and against all rows about which it says nothing
- rows that went on after the wide gap
- rows of 9 to 15 clicks and longer ones, rows under 28 dB and louder ones
- without any one of the encounters with most slow ends
- **the listeners:** the same count for rows of anybody and for other voices. If the range for other voices leaves out 1, we call it a lead for a new test.

## Will the test give an answer, and a true one?

We made up 100 tests for each line, with as many rows and encounters as the real one, from practice rows ([chance.py](chance.py), [chance.txt](chance.txt)). Lots decided which rows had a slow end, so at first nothing differed. Then we took own rows away.

| What the slow ends do | If the test is like the practice recorder in the Gulf |
| --- | --- |
| Nothing | 99 "no sign", 1 "sometimes" |
| One of four is a full stop | 78 "no sign", 11 "fewer rows at first", 7 "sometimes", 4 open |
| Every second one is | 65 open, 21 "sometimes", 11 "fewer rows at first", 3 "no sign" |
| Three of four are | 91 open, 9 "a full stop" |
| Every one is | 98 "a full stop", 2 open |
| The whale waits 5 s longer and goes on | 69 open, 24 "fewer rows at first", 7 "no sign" |

So commas and full stops can be told apart, and a longer breath was never taken for a full stop. A mixture will mostly stay open. **If the encounters of the test are as crowded as those of our practice recorder in the Pacific, the answer is open in all 100, whatever the whales do.** The two low marks lie far apart there.

## What we have seen

**Practice.** All rules were settled on the two practice recorders of T-3250, dep01_s6 in the Gulf and phr_a_04 in the Pacific ([practice.txt](practice.txt)). All rows of its tables there came out the same, apart from 12 at an edge of the sound. In the Pacific we have 116 slow ends and 98 at full pace. The same voice makes .29 rows in the 10 s before and .34 in the 10 s after a slow end, and .28 and .36 for an end at full pace. What is left would be .97, a comma. In the Gulf there are only 11 slow ends, with .57 before and .46 after, against .29 and .44. What is left would be .50, half a full stop. These are two encounters and four, far too few for an answer.

**How we chose the voice.** We tried the voices of T-3086 first. They end at a delay of 6.6 ms. Then we compared other ways by how clearly rows within 10 s stand out from rows minutes apart. We did not look at how the rows end. With the one we took they stand out about 1.7 times as clearly, in both seas, so about a third of the rows is enough for the same precision.

**What we tried first and dropped.** We cut rows at the first gap of a quarter of a second before we asked how they end, and that put the slowest ends into the wrong kind. We took one whale for two, and it looked as if whales wait for each other. We counted a next row as the same voice from a fixed likeness on, and the plan could hardly have said "a full stop", whatever the whales do. We took out by a straight line how much a whale had been calling before, and that takes out only a part. Two agents that had not worked on the plan read it before anybody else. They found the torn rows, the rows in between, the longer breath, the weak spot of the low mark, and that our rule for echoes dropped some loud rows and kept their fainter copies. Before all this we had looked for squeals and for codas near the rows, and found too little to test.

**Tags.** We also looked at the open table of tagged whales off Dominica ([S19A](../../SOURCES.md#s19a-retagged-deployment)). After 27 of its 36 slow ends the tagged whale begins its next call within 3 s. That looks like a comma. But 32 of the 36 come from one whale on one day.

**Of the test recorders** we know what T-3250 has published, also when each row begins. We have counted rows, kinds of end and encounters. For T-5015 we looked at the first quarter of a second after the slow ends and before the rows, and for another question at the sound before 115 rows. For T-5028 we counted clicks and pace. We know from T-3086 that in the Gulf the next call of 5 to 9 clicks comes from the same voice in about half of the cases. The sound of many of the stretches is still on our disk from T-5015. We have never looked at which row follows after which end, nor at the voice of any row there.

**We expect** "no sign of a full stop", because of the tags and of the practice in the Pacific. "Open" would not surprise us.

## What it cannot show

- **Who clicks.** "The same voice" is a likeness, not a whale.
- **Silence.** We hear only quick rows of five clicks or more. A whale that goes on with slow clicks or with a short call seems silent here, and so does one that turns away and gets too faint.
- **A sign or a trace.** A slow end that only tends to come late in a talk, when the calling stops soon anyway, makes the number smaller, too. So "sometimes a full stop" would not mean that the slow end stops anything, or that it tells anybody. If more own rows stand before the slow ends and no fewer after them, we say so.
- **What the slow end is for.** If it is no full stop, we still do not know why some rows slow down and others stop at full pace.
- **Hunts.** Some rows may be hunts. [T-5015](https://github.com/DenisSergeevitch/whales2human/pull/5015), still under review, finds that at most 29% of the slow ends can be hunts that went on without our hearing it.
- **Other whales, other seas.** The recorders lie in one region.

## Order of work

This plan, the programs and the practice output are public first. Then we read the stretches, lay the rows of the third check, and run the count once. Afterwards an agent that has not seen our programs counts again, from the published tables and the list below. It has to come to the same words, and to the same number within .02. If not, there is no answer until we know why. We publish the result whatever it is. If we have to change anything, the page will say what and why.

## For whoever counts again

near.py writes two tables. In the first every row has its kind (slow, pace), its own clearness (clear), how many other rows begin near its end (soon), how many clicks the second reader hears after it (goes_on), and the seconds of sound after it (room). Its end is sure if soon is 0 and goes_on is less than 3. Under before and after stand the rows near by, each as seconds : likeness : clearness. The second table holds the pairs that set the marks.

- *Clear* (c) is the product of the odd and the even voice of a row, not below 0. *Likeness* (l) of two rows is the mean of odd × even and even × odd.
- *Low mark* (o), one for all recorders: the sum of l over the sum of √(c₁c₂), for the pairs called "minutes", and again for those called "together". All these rows have 22 dB or more. At most 60 pairs of each kind are drawn by lot from a stretch. Rows that sound "together" do so for more than .15 s, and fewer than half of the clicks of the shorter one repeat the other row at one delay.
- *Own rows* of row r on one side: the sum of l − o·√(c_r c_j) over the rows j on that side. *After:* j begins .6 to 10 s after the last click of r. *Before:* the last click of j comes .6 to 10 s before the first of r. *Late:* j begins 10 to 20 s after the last click of r, for rows with 20 s of sound after them.
- *Left:* for each encounter with both kinds take the mean of the own rows after and before its n slow ends, A and B, and the same for its m ends at full pace, a and b. Its weight is w = n·m/(n + m). Left is (Σ w·A ÷ Σ w·B) ÷ (Σ w·a ÷ Σ w·b). For the later look A and a are the late rows.
- *Range:* the 2.5 and 97.5 percentiles of 10,000 draws of these encounters with replacement. Draws in which one of Σ w·B, Σ w·a, Σ w·b is not above 0 are left out. The arms are multiplied by `factor` of [cover.py](../day-intervals/cover.py), with the weights w, largest first and divided by the largest. *Worth:* the squared sum of w over the sum of its squares.
- *Anybody:* the number of rows on that side. *Other voices:* that number less the own rows, on the scale from 0 to 1.
- *Echo:* as in T-3250. A row is left out if it repeats a louder one at one delay of 2.5 to 450 ms, with at least five clicks and six of ten of those that fall together. Rows of the table of T-3250 always stay.
