# Plan: two numbers for the ground

27 December 2026, 06:03 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any of the 217 recordings of the test was opened for this question

## The question

A microphone 10 m above the sea floor hears each click of a sperm whale twice within some thousandths of a second (ms): straight, and off the ground. In [T-2959](../../theories/current/seabed-copy.md) we took one number from the second sound, its height. That number did not tell mud from rock.

The idea of @Tenischev is to take two:

1. **What comes back.** How much of the sound does the ground send back?
2. **The stretch.** How much longer does the ground make the sound?

**Before such numbers can say anything about mud, sand or rock, they must belong to the place. So we ask first: does one place give the same two numbers on other days?** T-2959 did not ask this about its one number.

Ship's sonars have long worked with two numbers. One takes the energy in the tail of the first echo as roughness and the energy of the second echo as hardness. A rougher ground of the same stuff has a lower peak and a longer tail ([Hamilton 2001, DSTO-TN-0401](https://www.dst.defence.gov.au/sites/default/files/publications/documents/DSTO-TN-0401.pdf)). A short search found nobody who took them from the clicks of whales.

## How the two numbers are measured

[two_numbers.py](two_numbers.py) does it. How the clicks of one whale are found and how its echo off the ground is followed is unchanged from T-2959 ([rules there](../seabed-copy/plan.md), [way.py](../seabed-copy/way.py)). The energy in the sound is added up in 64 bits, and each piece of sound is cut to the sample. These were the two slips of T-2959. No whale behavior is forecast here.

- **The angle** follows from the delay of the echo: its sine is the delay over 13.3 ms.
- **A whale counts** if the way of its echo through the minutes scores 2 or more, is not that of its own second pulse, and holds 3 minutes or more at 22 degrees or steeper. There the ground answers 5 ms after the click or later, and the second pulse, at about 3 ms, is out of the way.
- **The first return** is the earliest peak, at most 40 of 100 before the way, that has a fifth of the highest energy and stands 4 times over its noise. The minutes of a whale are laid over each other there, each weighted by one over its noise squared.
- **What comes back** is the energy from .2 ms before the first return to 2.2 ms after it, in decibels of the click's own. A little later the copy of the second pulse would come. -20 dB is a hundredth, -30 dB a thousandth.
- **The stretch** is the share of this energy that comes later than .15 ms after the first return. 0 would be an echo as short as the click.
- **Too little to tell:** energies under 1.6 of 10,000 (-38 dB) are set to that value, and the stretch divides by twice that at least.
- **The noise** of what comes back is read 14.5 to 19 ms after the click and divided by the root of the number of minutes.
- **What stays with the whale** is taken off, the same for every whale: a table from the whales of T-2959 of what usually is left at each delay while the ground's echo is elsewhere ([leftover.csv](leftover.csv)).

**Do we get back what we put in?** We laid echoes of known size and stretch into the real clicks of 40 whales, where the ground cannot answer, and measured them like real ones ([laid_in.py](laid_in.py), [laid_in.txt](laid_in.txt)):

| Put in: stretch | Measured, for echoes of -28, -22 and -16 dB | In plain words |
| ---: | ---: | --- |
| 0 | .07, .06, .07 | a sharp echo is seen as sharp |
| .30 | .32, .34, .35 | right |
| .60 | .64, .62, .63 | right |
| .80 | .78, .80, .80 | right, but only 54 of 120 such echoes could be followed. Of sharp ones it was 101 |

What comes back reads about 1.7 dB too low, whatever the size and the stretch. That does not matter for a comparison.

## What we saw on known sound

All numbers above and all rules below were chosen on the 82 Gulf recordings of T-2959. On them we tried five ways to take off what stays with the whale, more than 30 windows for the two numbers, and many limits on noise and minutes. **So the following is a lead and no proof** ([earlier.txt](earlier.txt), 48 recordings, 7 places):

- Two recordings of one place differ by .19 in the stretch, of two places by .27. Chance does as well in 6 of 1,000 tries. For what comes back it is 4.0 and 6.4 dB, 18 of 1,000 tries.
- The first return alone, close to the number of T-2959, does not hold up: 77 of 1,000 tries.
- It hangs on few places. Without S1 moved both numbers fall short (.15 and .31).
- **The ground does stretch the click.** A perfect copy would have a stretch of .03. The middle of the places lies between .37 and .84.
- The amount is alike at one place, the exact course is not ([earlier_course.txt](earlier_course.txt)).

21 of these hours were read again from beginning to end with the programs of this test ([known_hours.csv](known_hours.csv)), and 19 had whales that count. The middle whale of a recording gave the same as before within 1.7 dB and .07, in the middle of the 19.

## The new sound

BOEM, Cornell and WHOI, 197 kHz recorders on the northern slope of the Gulf of Mexico ([doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22)). **217 hourly files, 276 GB, from 18 recorders at 8 places** ([hours.csv](hours.csv), [recorders.csv](recorders.csv)). [choose_hours.py](choose_hours.py) chose them by this rule ([hours.txt](hours.txt)):

1. @abarsegov's table of T-2666 lists rows of clicks in the first two minutes of the files. An hour can be chosen if its loudest row has 21 dB or more over the noise. Loud whales are near, and near whales are heard at steep angles.
2. Left out are hours less than 2 days from any recording that we opened before at this recorder, and S9 from 2 April 2020 on, as that file folder holds the sound of S7 (#2700).
3. Left out are hours within 3 h of a list of possible calls that a later test of ours needs unopened. Only the program looks into this list. Its SHA-256 is in hours.txt.
4. From the loudest down, each at least 2 days from those taken before. 28 hours a place, shared evenly by its recorders. S1 moved has only 21.

Nobody has measured the ground's echo in them, as far as we know. But they are not untouched: T-2666 read their first two minutes, and in T-2871 we looked for calls in four pieces of about 14 s of every file, later in four more.

## The rules

**Unit: one recording.** Its value is the middle of its whales. The angle is taken out first, by one curve for all places (second degree in the sine of the angle, least squares over all whales). Whales with more noise than -36 dB do not count, nor do whales with more than 5 of 100 clicks cut off at the end of the recorder's scale (98 of 100 of it or more). A place needs three recordings.

**The count** ([rules.py](rules.py)): the recordings are ranked by the number, and the sum of squares of the ranks between places is divided by that within them. Then the places are dealt out by lot among the recordings, 20,000 times. *Chance* is the share of lots that do as well.

| Rule | Yes if | In plain words |
| --- | --- | --- |
| **1. What comes back** differs between places | chance .025 or less, or .05 or less if the other rule has .025 | one place sends back about as much on other days |
| **2. The stretch** differs between places | the same | one place stretches a click about as much on other days |

**The answer is "both numbers", "one number" or "not shown".** There is no other way to a yes.

**Beside it, without a vote:**

1. *Another recorder at the same place.* Rules 1 and 2 could be true of a mooring and not of the ground. So we count again with the recorder as the unit, the middle of its three recordings or more. Six places have two to four recorders. If this fails, the page says "one mooring" and not "one place".
2. *Foretelling.* Do the recordings of T-2959 put the places in the same order as the new ones?
3. How much nearer is a guess for a new recording if the place is known?
4. The late energy alone, the first return alone, and the course of the echo ([course.py](course.py)).
5. What books, sediment cores and layers say about these places. We look them up after the count.

## What else could make one place look alike

| Rival | What we do about it |
| --- | --- |
| The angle. Each place has its own depth | It is taken out first |
| Noise and loudness | Both are taken out as well, and the count is repeated |
| The click itself. Some whales click longer than others | The stretch of a perfect copy of each whale's clicks is measured. It should not differ between places. We subtract it and count again |
| An echo that is not there | The same window at 14.5 to 19 ms, where the ground cannot answer, should show nothing and no places |
| Clicks too loud for the recorder. A cut click makes its echo look strong | Such whales are left out by rule |
| One odd place | Each place is left out once. If a yes hangs on a single place, the page says so |
| The anchor below the microphone | On known sound nothing comes from there, less than -38 dB |
| Stretched echoes are harder to follow | They are missed more often, at every place. That makes places look more alike, not less |

## How sure, and when to stop

If the places are as far apart as they seem, 10 recordings each show it in 99 of 100 tries. If they are half as far apart, 14 recordings each show it in 83 tries for what comes back and in 65 for the stretch ([power.txt](power.txt)). So a "not shown" would not mean that all mud is alike.

Every hour of the list is read once, all of it, and counted once. A file that cannot be read after three tries is named and left out. No hour is added. If a program fails and has to be mended, the page says what was changed and when. All whales and all numbers go on the page or beside it, whatever they say.

## Commands

    python3 choose_hours.py hours.csv CLOSED > hours.txt
    python3 read_hours.py hours.csv SETS 4
    python3 two_numbers.py whales.csv courses.csv SETS/*.pkl
    python3 rules.py whales.csv earlier.csv > rules.txt
    python3 course.py whales.csv courses.csv earlier.csv earlier_courses.csv > course.txt

## Note of 27 December 2026, 06:31 UTC, before the count

152 of the 217 hours are read. **Nothing has been counted, and nobody has looked at either number.** We have seen how many clicks and whales each hour holds, no more. The rules and the list of hours stay as they are.

**A sentence above is wrong. 87 of the 217 hours were opened by us before,** for the echo remover ([T-2975](../../discoveries/distil-echoes.md)): S1 6, S3 16, S6 16, S7 5, S9 15, S1 moved 5, S3 moved 12, S9 moved 12. Its [list](../distil-echoes/hours.csv) names them. choose_hours.py asked only the lists of T-2871 and T-2959.

- **What T-2975 took from them:** the length, the distance and the depth of each whale in the first 43.75 minutes. In 68 of the 87 hours it followed the delay of the ground's echo, with the height that T-2959 gives for each place, and for S7 with that of mud.
- **What it did not measure:** how much comes back, and for how long. No number from these hours is in this plan.
- **What we knew from it:** over all its places together, the right ground read the length of a whale no better than sand or rock.
- **What follows:** both rules will also be counted without these 87 hours and with them alone ([after.py](after.py)). This has no vote. The table of recordings will mark them.

Others have opened a few more: the first five minutes of five hours for [lines of surface echoes](../../theories/current/echo-lines.md), one hour for [machine beats](../gulf-beats.md), two for [weak pulses in a pause](../gulf-midpoint/plan.md). Four were practice hours of T-2666. None of these tests looked at the ground.

**What books expect of the two numbers** was worked out before the count, too ([books.py](books.py), [books.txt](books.txt)). Mud should send back little, and late, because sound goes in and comes back from inside. Fine sand should send back much and short, gravel much and long. This is a picture to hold the places against. It is no rule.

## Note of 27 December 2026, 06:53 UTC, after the count

The count was made at 06:43:42 UTC with the commands above: **both numbers** ([rules.txt](rules.txt)). It stays as it is. Everything in this note was found afterwards and has no vote.

**A rival that this plan did not see: the box.** Every recorder is a box with a number, and the boxes moved from place to place. The two places that stand out are S9 (box RH407) and S3 moved (boxes RH405 and RH407). So the box could make the numbers, and not the ground. What speaks against it so far is one whale: RH405 also stood at S7, and there it gave a low number.

**So we read more hours of RH405 at S7:** all 76 other hours of that recorder in which @abarsegov's table has a row of clicks of 18 dB or more, 97 GB ([box_hours.py](box_hours.py), [box_hours.csv](box_hours.csv)). They are measured like the test and do not enter its count. If the box made the numbers, RH405 would give at S7 what it gave at S3 moved, about -17 dB and .88. The recordings of RH405 are dealt out by lot between its two places, 20,000 times, for each number. Nobody has opened these hours for this question before 06:53 UTC.

**A second slip in this plan.** It says that the second pulse of a whale comes at about 3 ms and is out of the way. In about a fifth of the whales it comes 4 to 5.5 ms after the click and stands in the window of the ground's echo. So both rules are also counted with only those whales whose first return comes 6.5 ms after the click or later.

## Note of 27 December 2026, 07:12 UTC, the further hours

The 76 hours of box RH405 at S7 were read by 07:06 UTC, every checksum right ([box_recordings.csv](box_recordings.csv)). In 10 of them the program followed 23 lines that count ([box_whales.csv](box_whales.csv)). Judged as announced above, S7 lies below S3 moved with the same box ([later.txt](later.txt), part 6): the stretch is .31 against .88 (chance .0002), and what comes back is -21.6 against -17.4 dB (chance .027).

**But 18 of the 23 lines are probably no whales. They are like the propeller of a ship.** The program finds a whale by a line of echoes off the sea surface, and the delay of such a line changes as the whale swims. Here the lines stand still or lie at one, two, three, four and five times one beat, 6 to 10 beats in a second. The test itself has 5 lines of 249 that stand as still and none at multiples. Without those 5 both rules hold as before. We had not thought of ships in this plan.

So these hours say that the box alone does not make a click long. They do not compare whales with whales, and the page says so.

## Note of 27 December 2026, 09:04 UTC, after the review

@DenisSergeevitch asked which delay makes the cut at 22 degrees. **The plan did not name it, and it should have.** The cut asks the delay that the program follows, that of the strongest return. The two numbers and the angle that is taken out begin at the first return, which can come up to a third earlier. So 58 of the 249 whales have a first return before 5 ms and stand below 22 degrees in the table. The sentence above, that the ground answers 5 ms after the click or later, is right for the followed delay only.

Counted without them, 191 whales: .0001 for what comes back and .00015 for the stretch. Without S3 moved as well: .039 and .071 ([details](details.md#the-cut-at-22-degrees)). The count of the plan stays as it was made.
