# Plan: one microphone says how far away each whale is. Is it right?

26 December 2026, 04:46 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any sound of the test was fetched

## The question

[T-2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) hears a whale through its echoes. A click reaches a microphone on the sea floor three times: straight, a moment later off the ground under the microphone, and much later off the surface. The ground's copy tells the angle. The surface echo tells the detour. That page says that both together are the address of the whale, its distance and its depth. It also says what is missing: "Nobody has measured these whales." Two reviews asked for whales of measured distance or depth, or for a second microphone on the same clock.

@Tenischev set the goal: check the distance that our program gives against microphones that know the place. **This is that check. One microphone says how far away each whale is, how deep, and which clicks are its own. Four other microphones are the judge. They use arrival times alone and no echo.**

**Before us.** One microphone and two echoes were enough for distance and depth in open water for [Laplanche and others 2005](https://doi.org/10.1121/1.2033567). [Nosal and Frazer 2006](https://doi.org/10.1016/j.apacoust.2006.05.005) followed the practice whale of this plan with the surface echo at four and more microphones. In this project @vezmenov asked whether single echoes at one Bahamas microphone can name the whale, and they could not ([T02](../../theories/current/bahamas-echo.md)). @eugeneasib showed that one echo leaves the distance open ([T-2591](../../theories/current/echo-image-constraint.md)). @crimeacs checked the drift of an echo against a tag, and wrote that nobody had compared it with a known dive at a far microphone ([T-2800](../../theories/current/echo-direction.md)). New here: one microphone on the ground against a measured place, with several whales at once.

## The sound

Six microphones on the floor of the Tongue of the Ocean, Bahamas, about 1,650 m deep and 4 to 5 km apart, recorded by the US Navy's range and given to the Monaco workshop of 2005 ([SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings)). 48,000 samples a second.

| | Practice | The test |
| --- | --- | --- |
| Day | 30 March 2002 | 25 March 2002, 22:40:49 to 23:00:49 UTC |
| Whales | one | several. [T-1254](../../discoveries/shared-course.md) followed five, three of them for ten minutes or more |
| Microphones | G, H, I (25 minutes), J (10 minutes) | A, B, C, E, F (20 minutes). D is nearly silent, 63 clicks, and is left out, as in T-1254 |
| Files | [17](practice/recordings.sha256) | 20 of the 24 in [bahamas.sha256](../adeon/bahamas.sha256): `3M_ch4`, `3M_ch5`, `3M_ch6`, `3S_ch5`, `3S_ch6` |

**What we know of the test.** We have not fetched its files. We have read the [plan](../adeon/bahamas-plan.md) and the [program](../adeon/bahamas.py) of T-1254. Of its results we know how many whales it found, their scores, that they share a course, and the speed of sound that fitted best. We have not looked up a place, a depth or a distance of these whales. From T02 we know that single echoes at one microphone matched five other tracks no more often than chance. All rules below were chosen on the practice day.

## How one microphone does it

[ear.py](ear.py). It gets the sound of one microphone, its depth, and its height over the ground, 4.5 m. The makers of the range write "4-5 meters off the sea floor" ([Ward and others 2008](https://jcaa.caa-aca.ca/index.php/jcaa/article/download/1992/1739/2129)). It is the way of T-2975 and [T-2959](https://github.com/DenisSergeevitch/whales2human/pull/2959) with their numbers, fitted to 48,000 samples a second and to deeper water.

1. **Clicks.** The sound from 3 to 20 kHz, its energy every .25 ms, over the middle energy of that second. A click is the loudest step within 4 ms on either side, 14 dB or more.
2. **Lines of surface echoes.** After every click we take the level in each ms up to 1.6 s, 40 dB at most, less the mean level around it (4 to 14 ms before, 6 to 19 ms after). What lies under a click 3 dB louder than ours is left out (2 ms before it to 8 ms after). These values are added up in columns of 5 s and three neighbouring ms, divided by the root of their number, 2.5 at most either way. A line is a minute, twelve columns, with one delay and one steady drift from −1 to 1 ms a second in steps of .05. Its score is the sum over its columns divided by the root of their number, eight columns or more. Lines of 7 or more count, the best first, none within 25 s and 12 ms along a better one. Delays from 25 ms on.
3. **Whose click?** A click belongs to the line if the energy at the place of the echo (1 ms before to 4 ms after) is twice that just before it (13 to 3 ms before). The same at twelve wrong places, 17 to 63 ms beside, tells the share that belongs by chance. A line needs 8 true clicks, and half of its clicks have to be true.
4. **Whales.** Lines are joined if they follow each other by .45 to 2.6 minutes and the echo goes on where its drift lets expect it. The misfit is the difference in ms divided by 1 and the minutes between them, plus half of these minutes, 5 at most. The line with the least misfit is taken. A whale has four lines or more. Of two whales that share more than half of the clicks of the smaller one, the smaller one goes, because a click has one surface echo.
5. **The copy off the ground.** For each click of a line the likeness of the click (.25 ms before to .6 ms after its peak, 3 to 22 kHz) with the 16 ms after it, as a complex number. Neighbouring clicks up to 3 s apart are multiplied delay by delay and averaged, for thirteen drifts from −.36 to .36 ms a minute. What the whale's surroundings do by chance drops out, the copy stays. We divide by the noise and take off the middle over 1.2 ms on either side.
6. **The whale's own later pulses.** A sperm whale's click has a second and a third pulse from inside its head, always at the same delay. They look like a copy off the ground. **One microphone can tell them apart: they follow the surface echo just as they follow the click. The copy at the angle of the straight way follows the click alone.** So we do step 5 once more for the places of the surface echo. The own pulse is the delay between 2.2 and 9 ms with the most strength after the click (8 at most), after the surface echo (8 at most) and, counted half, at twice the delay (6 at most), each in units of its scatter over the delays. It has to have 2 after the click and 8 in all. Then .35 ms on either side are closed for the copy.
7. **The way of the copy** through the lines of the whale: strength squared and halved, 12 at most, less 3.5. A step may miss the drift by .06 ms, a little more after a longer break (the square of the miss is taken off), and .3 are taken off for each change of drift. Closed is what would need a whale faster than 4 m/s, more than 60 m above the surface or below the ground, or a sine over 1.03. The way that collects most is the copy. Its mean per line is the score, 4 or more counts.
8. **Distance and depth.** With u the depth of the microphone, t the delay of the surface echo in m (1.5 m for each ms) and s = delay of the copy · 1500 m/s / (2 · 4.5 m), from .02 to 1: distance r = (4u² − t²) / (2t + 4us), depth u − r s. This is the formula of T-2975, unchanged.

## The judge

[place.py](place.py). **The tracker is not ours.** It is the published program of @abarsegov ([bahamas.py](../adeon/bahamas.py), T-1254), unchanged, with its five whales. It knows the arrival times at all five microphones and no echo. We take each of its places (every 20 s where it finds one) and straight lines between them.

- **Which whale is it?** A click that microphone A gives to a whale must arrive at B, C, E and F at times that the judge's place lets expect (sound 1,495 m/s as in T-1254). We count at how many of them an arrival lies within 12 ms, for the clicks within 45 s of a place, and take off the same count at 24 wrong times, 50 to 330 ms beside. The whale of the ear is the judge's whale with most support, if that is .75 microphones or more and twice that of the next whale. Otherwise it has no judge and does not count.
- **How far off?** For each line within 45 s of a place: distance by the ear over distance by the judge, less one, without its sign. The middle over the lines of a whale is its error. It takes two such lines.
- **Whose click is it truly?** The judge's whale for which most other microphones hear the click at the right time, two or more, and more than for any other whale. Else nobody knows.

**The unit** is one whale at one microphone. If the ear has it in two pieces, their lines are put together. The limits come from drawing these pairs again, 10,000 times. They are not independent: up to five pairs are the same whale, and all come from one encounter of 20 minutes. So a rule is held only if it holds without any one whale and without any one microphone, too. This is a check of an instrument and says nothing about whales elsewhere.

## The rules

It takes eight pairs that count: known to the judge, a score of 4, four lines, two of them near a place of the judge. Fewer: no verdict.

1. **The distance is right.** *Held:* wrong by 20 in 100 or less in the middle of the pairs, with an upper 95% limit of 30 or less, and 20 or less without any one whale or microphone. *Not held:* the lower limit lies above 20. Else undecided.
2. **It takes both echoes.** A guess would be easier: the surface echo alone, and every whale 700 m deep, as the practice whale was. *Held:* both echoes are nearer to the truth than this guess. The mean difference lies below zero with its whole 95% interval, and also without any one whale or microphone. *Not held:* the whole interval above zero. Else undecided.
3. **The depth is right.** The same comparison for the depth: both echoes against the guess of 700 m, in m.
4. **The echo sorts the clicks.** Here every whale that the ear hears counts, also those with no distance and those that the judge is not sure of. So a whale that the ear has mixed from two counts, and counts against us. Its whale is the one with most support. Of all its clicks that the judge knows, how many are of that whale? *Held:* 80 in 100 or more over all of them, lower limit 70 or more. *Not held:* the upper limit lies below 80. Else undecided.

We will also show, without a verdict: every whale of every microphone with its numbers, also those that do not count, and why; how many of the pairs of a whale and a microphone the ear has; the guess of 430 m of T-2975; the distance with the copy of another whale; other heights of the microphone from 4 to 6.5 m; the share of right clicks if nothing is sorted; and whether two microphones read the same own pulse, and so the same size, for the same whale.

## What practice says, so what we expect

**The real practice day** ([output](practice/count.txt), [tables](practice)), first ten minutes, with the judge at G, H, I and J:

| Microphone | Distance by the ear | By the judge | Wrong by | Guess of 700 m wrong by | Depth by the ear, by the judge |
| --- | ---: | ---: | ---: | ---: | ---: |
| G | 1,046 m | 1,067 m | 3 in 100 | 9 | 650, 751 m |
| H | 4,095 m | 4,524 m | 10 | 23 | 518, 727 m |
| I | 4,269 m | 4,460 m | 4 | 23 | 560, 736 m |
| J | 3,347 m | 3,062 m | 10 | 16 | 662, 736 m |

At G the ear hears this whale in two pieces. The second one, with a score of 2.1, does not count. It would be wrong by 14.

- **The guess fails even with the right depth,** because sound runs faster in the warm water near the surface. So its echo comes sooner than the formula says. Both echoes suffer less from it.
- **The depth is too small** by 74 to 209 m, more for far whales. So we do not expect rule 3 to hold.
- **In a crowd** ([scenes.txt](practice/scenes.txt), [program](practice.py)): we laid the practice whale over itself 3 to 5 times, from other microphones and moments, and pressed together in time to make smaller whales. In 45 such scenes the ear read the copy as it reads it for the whale alone in 147 of 157 cases. The own pulse was named in 127 and right in 126.
- **Sorting clicks** ([two.txt](practice/two.txt), [program](two.py)): the first and the second five minutes laid over each other make two whales about 400 m apart, the hardest case. At G and H the ear hears them apart, 676 of 756 clicks are right. At I and J it hears one whale mixed from both. All together 1,017 of 1,296 clicks are right, 78 in 100, against 52 without sorting.
- **The judge is good enough.** On the practice day its places lie 7 to 77 m from those that we found from arrival times and echoes together, but for two in a gap, which lie 300 m off.

We expect rules 1 and 4 to hold. About rule 2 we do not know: if all whales hunt near 700 m, the guess is hard to beat. Rule 3 should fail.

To see that the program runs through, we gave it practice files under the names of the test files.

## What could fool us

| What else could make it look good or bad | What we do about it |
| --- | --- |
| **Whales that the ear mixes up drop out,** because the judge does not know them | In rule 4 they stay in. For rule 1 we say how many drop out |
| **The judge and the ear hear the same clicks.** | They use different things: the ear what follows a click at one microphone, the judge when it comes to the others |
| **The judge's whale is wrong** or a ghost of crossing arrival times | Its program was published before. In slid recordings its best score by chance was 8, its five whales scored 48 to 286. We show each whale's support and the count without each of them |
| **All whales are about equally far,** so any number would do | Rule 2, and the copy of another whale put in place of the right one |
| **The height of the microphones is not 4.5 m,** or the ground slopes | We show 4 to 6.5 m. On practice 5.0 m would fit best |
| **We picked what fits** | Every whale of every microphone is listed. The rules and all numbers stand here |

## What this cannot show

- One encounter, one place, deep and quiet water, loud clicks. A recorder in shallow or rough water may do worse.
- Hunting clicks only. Whether the echo names the caller of a call is another question, and at a Pacific reef it did not ([page](https://github.com/Tenischev/whales2human/blob/echo-tells-who/theories/failed/echo-tells-who.md)).
- The judge has no tag. Its own error is some tens of metres.

## Commands

```sh
python3 count.py hear FOLDER             # the 20 files; writes whales.csv, minutes.csv, clicks.csv, places.csv, arrivals.csv
python3 count.py > count.txt             # the verdicts, from the tables alone; writes every_whale.csv
```

The practice, with its 17 files in FOLDER:

```sh
cd practice && python3 ../count.py hear FOLDER practice && cd .. && python3 count.py practice > practice/count.txt
python3 practice.py read FOLDER 0 45 practice/scenes.csv && python3 practice.py practice/scenes.csv > practice/scenes.txt
python3 two.py FOLDER practice/two > practice/two.txt
```

*Note of 12:22 UTC, 26 December 2026, after the count.* No rule and no verdict changes. We went through this plan line by line once more and put three numbers on the page or its details that stood only in the outputs. By the judge of this plan the ear has 6 of 35 pairs of a whale and a microphone ([count.txt](count.txt)). Of the ten whales that count, nine are right within 20 in 100 by the better judge that we found after the count, the tenth is off by 21. And rule 4 with every heard whale the same, whatever its number of clicks: 64 in 100 instead of 68, not held either ([after.py](after.py) prints it now, [output](after.txt)).

*Note of 18:13 UTC, 26 December 2026, after the count, in answer to a [review](https://github.com/DenisSergeevitch/whales2human/pull/3251#pullrequestreview-6516154819) by @DenisSergeevitch. The verdict of rule 4 changes.* The unit above is one whale at one microphone, and its pieces are put together. For rules 1 to 3 the program did that. For rule 4 it drew the 19 pieces one by one and gave 54 to 79, "not held". With the 12 pairs the range is 49 to 81. It includes 80, so by this plan rule 4 is **undecided**. The plan also asks that a rule holds without any one whale and without any one microphone. For rule 4 the program had not looked at that. Now it does: 57 of 100 without whale 0, 78 without microphone A. No click, no piece and no other number changed. [count.py](count.py) and [recount.py](recount.py) count by pairs now and print the range by pieces beside it, for the practice day, too ([count.txt](count.txt), [recount.txt](recount.txt)). The same count without the two doubles of the judge comes to 80 of 100 (71 to 86), but to 74 without whale 0. So it is undecided there, too, and not "held", as we had written ([doubles.txt](doubles.txt)). The programs before this note are those of [f3b617fbc](https://github.com/Tenischev/whales2human/tree/f3b617fbc/experiments/measured-whales).
