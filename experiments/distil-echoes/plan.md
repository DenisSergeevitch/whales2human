# Plan: take the echoes out first, then listen

25 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6). The idea is @Tenischev's: we know now what [the waves](../echo-and-waves/plan.md) and [the sea floor](../seabed-copy/plan.md) do to a click. So put the two together, take the echoes out of a recording, and show that a listener then hears more. Naming the sea floor is not the goal. It is a means.

**Written before any of the sound of this test was read.** What we had seen before stands in the third section.

## The idea, step by step

1. A microphone near the sea floor hears every click three times: straight from the whale, off the sea floor, and off the sea surface.
2. **Off the sea floor.** The microphone hangs 10 m above the ground. This copy comes at most 13.3 ms late, 13.3 ms x sine of the angle. How high it is depends on the ground: on mud a twentieth to a fifth of the click, on sand and rock up to all of it.
3. **Off the sea surface.** This echo comes later the deeper the whale is and the nearer it is, from some milliseconds to a second. The waves smear it. So the echo of a deep whale is a long hiss, but the echo of a whale just under the surface is still as sharp as a click.
4. A listener who does not know this makes three mistakes. It takes a sharp echo for a second whale. It takes the copy off the ground for the whale's own second pulse, and so reads a wrong length. And it throws away the one thing in the recording that tells how far away the whale is.
5. So we name the echoes first. Then we take them out, and keep them as the whale's address.

**What is new here for the project:** a first step for every recording made at the sea floor, with programs to run it, and a test of what it is worth in three jobs of a listener. **Who is calling? How long is the whale? How far away is it?**

## What we knew before this test

All of this is from sound we had read before, mostly the 82 meetings of [T-2959](https://github.com/DenisSergeevitch/whales2human/pull/2959) and the 2,820 calls of [T-2871](https://github.com/DenisSergeevitch/whales2human/pull/2871) in the Gulf of Mexico. **It is exploration. The rules below were chosen on it.**

| Job | With the echoes left in | With the echoes taken out | In plain words |
| --- | --- | --- | --- |
| Who is calling | 91 pairs of calls overlap and start less than .5 s apart | 61 of the 91 are one call heard twice, 67 of 100 (54 to 77) | two of three "whales calling over each other" are one whale and its echo |
| How long is the whale | two readings of one whale agree for 49 of 100 whales | for 57 of 100, +7.5 (+3.4 to +11.6), 253 whales | a small but useful gain |
| The same, with the echo of another whale taken out instead | | for 49 of 100 | a sham gains nothing |
| The same, with the wrong kind of ground (sand or rock instead of mud) | | for 53 of 100 | half of the gain is lost. So it pays to know the ground |
| How far away is it | nothing in the click tells | the echo's distance goes with the loss of high tones, rank -.80 (-.86 to -.70), 359 whales | the echo tells |

**Tried and given up:** a program that marks echoes click by click in dense click lists. On 56 hours it found 30 new calls and lost 27. A sham that looked for echoes *before* the clicks, where none can be, did the same. And calls that the finder had thrown away because their own echo lay beside them: 15 more in 3,784. So **more calls are not to be had this way**, and this plan does not claim them.

**Beside islands** the length gains nothing and loses nothing: 44 of 100 before and after (109 whales). The equation is poor for rough rock, and then the program leaves the echo in. This test keeps to the mud of the Gulf for the length. A better model for islands is the next piece of work.

## Job 1. Who is calling?

**Sound.** The calls of five recorders in the Pacific that we have been reading since this morning for [another test](https://github.com/Tenischev/whales2human/blob/61e6c27efd/experiments/deep-callers/plan.md): Pearl and Hermes B 16, 15 and 13, Hawaii K 36 and 31 of NOAA's network at full quality (doi 10.25921/69ge-bc95). Their reading was finished at 12:10 UTC. It gave 1,260 calls (312, 193, 733, 22, 0). We have seen these counts, how many of them are fast, and on how many days they fall. **Nobody has looked at when one call follows another.** The finder is `whale.py` of that test. It takes 4 to 8 clicks of one shape in a row, 24 dB or more over the noise, with no other click of that shape within .6 s. We take the times, the gaps and the loudness of the calls and leave their echo readings closed, for the other test needs them unseen.

**Rule** ([who.py](who.py)). Take two calls of one recording that start less than .5 s apart. Lay the clicks of one against those of the other. If at least 4 clicks, and all but one of the shorter call, stand at one lag, give or take .75 ms, it is **one call heard twice**. If the second begins before the first has ended, the pair **overlaps**.

No whale can copy a call to a thousandth of a second. Three things check this:
- pairs that start 1 to 3 s apart, where no echo of a whale near the surface can be. In the Gulf 2 of 512 pass the rule;
- calls of two different recordings laid over each other by lot. In the Gulf 10 of 100,000 pass;
- an echo has lost something on its way. So the later one should be the weaker one.

**What made the echo?** The two models tell, for every pair. The ground cannot send a copy later than 13.3 ms, 19.3 ms at Pearl and Hermes B, where the microphone hangs 14.5 m high. And it takes something away: T-2959 measured copies of .29 of the click at Pearl and Hermes B (11 dB weaker) and .12 at Hawaii K (18 dB). So an echo that is later than this, or less than 5 dB weaker at Pearl and Hermes B and 12 dB at Hawaii K, came off the surface. The others may be either. This is an explanation, not a vote.

**Forecast.** The same as in the Gulf: most overlapping pairs are one call heard twice. **Held** if the lower end of the 95% interval lies above one in three, **failed** if the upper end lies below one in three, undecided otherwise or with fewer than 15 overlapping pairs. Intervals by drawing whole recordings.

## Job 2. How long is the whale?

The click of a sperm whale is a row of pulses that run to and fro in its head. The time between them tells the length of the whale. A copy off the ground 2 to 8 ms later looks just like such a pulse. **But the whale keeps its length, and the copy moves as the whale swims.**

**Sound.** Hours of the Gulf that nobody has read for this. [T-2666](https://github.com/DenisSergeevitch/whales2human/pull/2666) has looked at the first two minutes of every hour of 17 recorders and lists the click trains in [trains.csv.gz](../deep-gulf/). We take every hour in which this list has a train of 40 clicks or more and 28 dB or more, on days that are at least two days away from every call and every recording we have read. The recorder we practised on (dep01_s6) is left out, and so are the files of S9 from 2 April 2020 on, which [hold the sound of another recorder](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). That gives **260 hours on 193 days of 17 recorders** ([hours.csv](hours.csv)), in an order drawn by lot. We read the first 43.75 minutes of each. **The reading ends at 14:40 UTC today at the latest.** Hours that are not finished then are left out, whatever is in them. What was known of these hours: the table of T-2666, and that our call finder has looked for calls in four pieces of 18 s of every hour.

**Rules** ([lengths.py](lengths.py)). Steps 1 to 4 are those of the [seabed plan](../seabed-copy/plan.md), with the same numbers.
1. Every click of 28 dB or more over the noise. How like it is the sound in the 20 ms after it, from 3 to 25 kHz?
2. Whales are told apart by the line that the surface echo draws, 25 ms or more after the click. A click counts for a minute of a whale if its echo is there, twice the energy of the 10 ms before it. At least 8 clicks a minute, more than half of them truly the whale's by the count at twelve wrong delays, and at least 5 minutes, joined where the delay goes on within 5 ms a minute.
3. The likeness of two clicks at most 3 s apart is multiplied and averaged over the minute, for drifts from -.36 to .36 ms a minute.
4. The way of the copy off the ground through the minutes of a whale. It may go no faster than a whale can swim, 4 m/s.
5. **New: the ground is known.** For each angle the equation says how high the copy should be. The way is searched with this height: how much better does what lies there fit a copy of that height (.85 of the equation, give or take a factor of 1.65) than no copy at all? **A way that is the whale's own pulse is not taken.** That is a way which lies within .35 ms of the delay that the whale shows most over all its minutes, in more than half of the minutes, or which stays between 2.2 and 4.8 ms and moves by less than .8 ms. It is closed, .35 ms to both sides, and the search repeated, four times at most. If nothing is left, nothing is taken out. The grounds, density and speed of sound over those of the water: S1 1.10 and .9875, S1 moved 1.12 and .9975, S3 1.14 and .985, S3 moved 1.30 and .9725, S6 1.16 and .9825, S9 1.42 and .98, S9 moved 1.10 and .9925, as T-2959 measured them. S7 was not measured and gets 1.15 and .985. Wrong grounds as control: fine sand (phi 2.5) and limestone.
6. **The reading.** In each minute the mean likeness after the click, less its smooth course, in units of its scatter, for the first and the second half of the minute's clicks. The lower of the two counts. .25 ms before and after the copy are taken out. Then the minutes are averaged, each without its own copy. The highest peak from 1.7 to 8.4 ms is the reading.
7. **Each whale is read twice,** from the first and from the last of its minutes, with 2 minutes left out in the middle and at least 2 minutes on each side. The two readings agree if they lie within .15 ms.

**Forecasts** ([judge.py](judge.py)), intervals by drawing days of a recorder:
- **Rule 1.** With the echo taken out, the right ground in hand, more whales get two readings that agree than with the echo left in, **and** more than with a sham: the way of another whale's echo, of another day, taken out in its place, 20 times by lot for each whale. Held if the whole 95% intervals of both differences lie above 0, failed if the first lies below 0 or its upper end is under +2 of 100, undecided otherwise.
- **Rule 2.** The right ground does better than the wrong ones (mean of sand and rock). Same reading. This is what tells whether knowing the ground is worth anything.
- Shown beside them, no vote: the way found without any ground, all grounds taken to be mud, places .8 and 1.2 ms before and after the copy taken out (these should gain nothing), whales followed for 10 minutes or more, single minutes judged by other minutes at least 5 minutes away, and how often two whales of different days agree by chance.
- What we expect: rule 1 holds (4 in 5), rule 2 is close (3 in 5 that it holds). On the known whales it was +3.6 (-.4 to +7.2).

**The strongest objection:** if the copy stays where it is, both readings find the copy and agree on a wrong number. That speaks for leaving it in, so it works against our forecast.

## Job 3. How far away is it?

**Rule 3.** From the delay of the surface echo alone, with every whale taken to be 430 m deep (four fifths of the depth of the microphone at most): distance = (4 u z - t²) / 2 t, with u the depth of the microphone, z that of the whale and t the detour in m, 1.5 m for each ms. The judge is the water. It swallows high tones, more on a longer way. So the mean energy of the whale's clicks from 25 to 40 kHz less that from 10 to 16 kHz must fall with the distance. **Held** if the rank correlation over all whales with 3 minutes or more lies below -.5 with its whole 95% interval, failed if it lies above -.5, undecided otherwise. Same sound as job 2.

A rival: a whale that faces away sounds duller too. But the delay of its echo does not depend on where it faces. So this can blur the picture, not draw it.

## Job 4. How deep is it?

**Added at 13:13 UTC, while the hours were being read. Nobody has looked at anything that came out of them. We know only how many are finished (64 of 260).** It is where the two models meet, and nothing is guessed any more.

The copy off the ground tells the angle under which the microphone sees the whale: sine s = its delay / 13.3 ms. The surface echo tells the detour t over the surface. With u the depth of the microphone, the distance is r = (4 u² - t²) / (2 t + 4 u s), and the whale is at the depth u - r s.

**How we came to it.** On the known sound 20 of 359 whales sound at least 6 dB brighter than rule 3 allows for their distance. Seven of them come from one hour with eight whales (dep04_s6, 24 December 2019, 06:17). Both echoes together put all eight at 80 to 230 m, not at 430 m. So they were nearer than we had thought. Of all 295 known whales with a way of the copy half are at 319 to 536 m.

**Rule 4.** Two whales have the same delay of the surface echo. The one that hunts higher up must then be nearer, so more of its high tones are left. We take the brightness of each whale less the middle of the 41 whales nearest to it in the distance of rule 3, and compare it with the depth from both echoes, as ranks. The distance of rule 3 and the depth of the place are taken off both. **Held** if the whole 95% interval (days of a recorder) lies below 0 **and** at most one sham in 40 is as low: the ground's copy of another whale of the same recorder, 200 times by lot. Failed if the interval lies above 0, undecided otherwise. On the known whales: -.21 (-.34 to -.05), shams -.02, none of 200 as low ([known_whales.txt](known_whales.txt)). We expect it to hold, 3 in 5.

Rules 1 to 3 stay as they are.

## What we will show

- Every overlapping pair, every whale that was read twice and every whale with a distance, each with its place in the picture and a reason. No sample is left out. Groups that lie off a line get their own count and explanation.
- Every rule with its verdict, also if it fails. **A failed rule is not mended afterwards.**

## What this cannot show

- It says nothing about what a call means. It says whose call it is.
- Job 1 counts calls near the surface, for only their echo is sharp. Two whales that call together deep down are heard as two either way.
- The length is a number in ms. Nobody has measured these whales. Two readings that agree can both be wrong.
- One microphone, no second one to check the distance.

## Note of 13:32 UTC: the echoes taken out of the sound itself

**On sound that we knew, so a try and no rule.** Nobody has looked at the hours of the test yet. [clean.py](clean.py) presses each named echo of a call down to the noise around it, from .8 ms before its lag to 13 ms after it, and writes the recording again. [before_after.py](before_after.py) does this for all 98 stretches of the Gulf that hold one of the 114 known pairs, and lets the call finder listen before and after. Of 61 echoes that it had listed as calls 1 is left, and 4 scraps of echoes are new. All 181 calls are still there ([before_after.txt](before_after.txt)).

## Note of 13:39 UTC: limits by days

Still nobody has looked at the hours of the test. The plan draws whole recordings for job 1. Its 34 overlapping pairs come from 24 recordings, but from 14 days only, and one day has 9 of them. So we count its limits by days as well, and for all rules we show how much wider they get where few days weigh much, as @cheack and @abarsegov do in [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716) and [#2969](https://github.com/DenisSergeevitch/whales2human/pull/2969) ([days.py](days.py)). For job 1 that gives .38 to .80 by days and .28 to .92 widened, so one in three lies inside the widened limits. **The verdicts follow the rules above. The wider limits stand beside them.**

## Note of 13:41 UTC: reasons for dots off the line of job 3

Still nobody has looked at the hours of the test. [draw_distance.py](draw_distance.py) now draws every whale twice, with the distance from the surface echo alone and with that from both echoes, and gives a whale that is more than 6 dB too bright the reason "higher up" only if both echoes put it above 300 m. On the known sound that holds for 10 of the 20 bright ones, and all ten come back to the line. **But for the whales as a whole both echoes are no better than the guess of 430 m:** rank -.76 against -.80 for the same 295 whales. The way of the ground's copy is rough. So we expect it to explain the odd ones, not to sharpen the rest.

## Run it

    export KEEP=levels PACIFIC=pacific-work            # as in ../seabed-copy
    python3 who.py ../gulf-fast-start/calls.csv gulf_pairs.csv        # the calls we knew
    python3 list_calls.py pacific_calls.csv OUT/*.calls.json          # OUT: what scan.py of the other test wrote
    python3 who.py pacific_calls.csv pacific_pairs.csv                # job 1
    python3 lengths.py HOURS 5 && python3 lengths.py HOURS join       # jobs 2 and 3, about an hour
    python3 judge.py minutes.csv whales.csv

Python 3.11 with numpy, scipy, numba and soundfile.

## Note of 14:03 UTC: after the count

All 260 hours are read, the last one at 13:53:12 UTC. The first count followed at 13:53:50. The result stands on the [page](../../discoveries/distil-echoes.md). What changed in the programs after the count, none of it in a rule:

- The table of minutes is packed (minutes.csv.gz), it was over 1 MB. The test gives the same numbers from it.
- The lots of the shams of rule 4 came out in another order each time, so their middle was +.05 or +.06. Now it is the same every time. None of 200 was as low, before and after.
- A picture of every whale with a depth (`figure.py water`), because the count showed a cluster of whales near the surface that sound much too far away. The reason for it on the page was found after the count.
- [scale.py](scale.py) asks whether the distance is right in km and not only in order. It has no rule and was written after the count.

## Note of 15:17 UTC: checksums

[recordings.csv](recordings.csv) has name, size and MD5 of the 260 hours of the Gulf and of the 122 Pacific recordings with a call, as the public bucket gives them. The maintainer had asked for this on the page of the sea floor. Nothing else has changed.

## Note of 19:54 UTC: read again by somebody else, and a fault of our call finder

@GusevV1987 [read](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069) all 24 recordings with the 34 pairs again from the sound, with a program of their own. The same 19 of 34, each lag within .2 ms, and no copy in 65 pairs that start 1 to 3 s apart.

- **One pair should not be in the list.** The second call at 660.58 s of `PHR_B_13_200623_151615` is about 10 dB over the noise, and rule C asks for 24. We measured it again and got 9.5. The reason is in our finder (`_energy` in whale.py, taken over from the test in the Gulf): it adds up the energy in a running sum of 32 bits, and after a very loud moment an error of rounding stays in it until the piece of four minutes ends. The noise is then read too low or too high.
- [faint.py](faint.py) was written after this. It counts the pairs without the calls whose level no recording can hold and that are too faint when measured again (4 of 6 such calls, [faint.csv](faint.csv)), without the call that is listed twice, and with all 449 stretches of four minutes read again with a sum of 64 bits ([mended-calls.csv](mended-calls.csv), made with [mend.py](https://github.com/Tenischev/whales2human/blob/who-calls-next/experiments/who-calls-next/mend.py) of our next test). [Output](faint.txt): 18 of 33, 17 of 32, and with the mended finder, where 10 of the 1,260 calls fall out and 12 come in, 20 of 35.
- **The rule of job 1 stays met in every one of these counts,** and the count of the page stays the one that has the vote. No rule was changed.

## Note of 22:09 UTC: all 260 hours read again with the finder mended

The [review of 20:57 UTC](https://github.com/DenisSergeevitch/whales2human/pull/2975#pullrequestreview-6510317354) asked for the 260 hours again with a 64-bit sum, and for rules 1 to 4 beside the planned counts.

- **How.** [mended.py](mended.py) puts the mended sum in the place of the old one and calls [lengths.py](lengths.py), which is unchanged. The first hour was read at 21:10 UTC, the last one at 21:58. The same programs then judged both readings. No rule, no hour and no program of the count was changed.
- **How wrong was the noise?** By more than 1 dB in 197 of 1,820 pieces of sound, in 87 of the 260 hours: too low in 1.7% of the time, too high in 1.1% ([mended-noise.csv](mended-noise.csv)).
- **Rule 1, length:** planned +3.0 (+.9 to +5.3), held. Mended +1.9 (−.2 to +4.1), so undecided by the words of the plan. The second difference, less the echo of another whale, is +2.7 (+.6 to +4.8).
- **Rule 2, the right ground:** planned +.1 (−2.4 to +2.6), mended +.6 (−1.7 to +2.9). Undecided both times.
- **Rule 3, distance:** planned −.77 (−.82 to −.70), mended −.77 (−.82 to −.71). Held both times.
- **Rule 4, depth:** planned −.16 (−.27 to −.06), mended −.11 (−.24 to −.01), none of 200 shams as low. Held both times, the second time only just.
- **Which one counts?** The plan has no rule for two readings of the same hours. The mended one is the better reading, and it was made after we knew the planned count. So we take the more careful answer of the two: a rule counts as held only if it is met in both. That makes three of five, not four, and the page and its title say so.

## Note of 11:59 UTC on 26 December: all 260 hours read a third time, with the grounds of the sea floor page mended

lengths.py expects at each place the ground that [T-2959](../../theories/current/seabed-copy.md) had found in its first count. On 26 December that page was corrected, for it had used the same sum of 32 bits. With it mended some grounds of the Gulf come out different ([places_mended.txt](../seabed-copy/places_mended.txt)). So the numbers here that use a ground had to be read again.

| Place | before: density, speed of sound (water = 1) | now | In plain words |
| --- | --- | --- | --- |
| S3 | 1.14, .985 | 1.12, .99 | nearly the same mud |
| S6 | 1.16, .9825 | 1.18, .9875 | nearly the same mud |
| S1 | 1.10, .9875 | 1.34, .98 | denser |
| S3 moved | 1.30, .9725 | 1.20, .98 | less dense |
| S9 | 1.42, .98 | 1.18, .98 | less dense |
| S1 moved | 1.12, .9975 | 1.20, .9775 | a little denser, slower |
| S9 moved | 1.10, .9925 | the same | |
| S7 | 1.15, .985, never measured, taken as mud | the same | |

- **How.** [grounds.py](grounds.py) uses the call finder of [mended.py](mended.py) and puts in the new grounds. Everything else is [lengths.py](lengths.py), unchanged. It read the hours from 11:12 to 11:47 UTC, and nobody had looked at a number of them before. At 148 of 260 hours one check asked only which columns differ from the reading before: those that use the ground, and no other. No rule, no hour and no program of the count was changed.
- **Rule 1, length:** +1.1 (−.9 to +3.0), and less the echo of another whale +1.3 (−.6 to +3.2). Undecided, as with the finder mended alone.
- **Rule 2, the right ground:** −.3 (−2.5 to +1.9). Undecided, as before.
- **Rule 3, distance:** it uses no ground, so the numbers are those of the reading before.
- **Rule 4, depth:** −.11 (−.23 to −.01), none of 200 shams as low. Held, only just.
- **The control with plain mud** has no vote, but the page had drawn a warning from it: do not put in a ground that is too soft. The right ground had beaten plain mud by 2.7 (+1.4 to +4.1) and with the finder mended by 1.4 (+.2 to +2.9). Now it is .5 (−1.0 to +2.0), 9 whales against 6. **So the warning is withdrawn.**
- **Which reading counts?** As in the note before: a rule counts as held only if it is met in every reading. It stays three of five.

*Note of 15:09 UTC, 26 December 2026, after all counts:* **near lines.** The review of [#3248](https://github.com/DenisSergeevitch/whales2human/pull/3248#pullrequestreview-6515169385) asked how many single whales stand behind lines of echoes. The same question belongs here. Step 2 of job 2 tells whales apart by the line of their surface echo in one hour, so "a whale" of this test is a line and no counted animal. Looking at the tables we found that some lines run beside each other: when an echo moves fast, the pieces of one line can be joined to two.
- **The check.** Of two lines of one hour that lie 14 ms apart or less, in the middle over the time that both run, only the longer one stays. 14 ms is the limit of #3248: the ground's copy of an echo comes up to 13.3 ms later. Then every rule is counted again by [judge.py](judge.py), for all three readings ([near_lines.py](near_lines.py), [near_lines.txt](near_lines.txt)). We chose this after all counts were known, so it has no vote.
- **What came out.** 80 of 828 lines go, 81 of 836 in the mended readings. Rules 1, 2 and 3 say the same as before. Rule 4, the depth, held only just before. Its range now ends at +.003 with the finder mended and at −.004 with the grounds mended, too. As planned it is −.15 (−.27 to −.06).
- **What we make of it.** Three of five rules still hold in every reading, as the plan counts them. But the page says beside the depth that it hangs by a thread, and that the number of single whales is open.
