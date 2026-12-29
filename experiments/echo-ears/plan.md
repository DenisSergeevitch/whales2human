# Plan: do echoes help several microphones to place a whale?

26 December 2026, 07:07 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any sound of the test was measured

## The question

Several microphones on one clock can place a whale by triangulation: the same click reaches each of them at another time, and only one place fits these times. But each click also comes a second time, over the surface. A program that does not know this may take the echo at one microphone for the click.

@Tenischev set the goal: use all microphones that there are, find the echoes at each of them, compare the triangulation with the full sound and with the sound cleaned of echoes, and mend our model of the echo with what the comparison shows.

**This plan tests a step further, too: do not only throw the echoes away, use them.** Each microphone hears a click twice, so each microphone is two ears. Three microphones that know only the straight clicks give two differences of time for the three numbers of a place, so they cannot place a whale in the water. Six ears give five.

**Before us.** The sound is that of the Monaco workshop of 2005, where four teams followed this whale: Nosal and Frazer, Morrissey and others, Giraudet and Glotin, White and others ([overview](https://doi.org/10.1016/j.apacoust.2006.05.013)). Giraudet and Glotin left out differences of time that belong to echoes. White and others told echoes by how long they ring on. [Nosal and Frazer 2006](https://doi.org/10.1016/j.apacoust.2006.05.005) used the surface echo at several microphones, so using the echo is not new. New here: one program for all three ways, counted against each other with fewer and fewer microphones, and the numbers of the echo model learned from the whale itself. In this project [T-1254](../../discoveries/shared-course.md) placed the whales of another day with five microphones and the full sound, and [T02](../../theories/current/bahamas-echo.md) could not name whales by single echoes at one of them.

## The sound

30 March 2002, Tongue of the Ocean, Bahamas ([SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings)). Microphones on the sea floor, 48,000 samples a second, one whale.

| | Practice | The test |
| --- | --- | --- |
| Minutes | 0 to 10 | 10 to 25 |
| Microphones | G, H, I and J | G, H and I. The archive holds J only for the first ten minutes, and the fifth microphone not at all |
| Files | 8 of the 17 in [recordings.csv](recordings.csv) | the other 9 |

**What we know of the test.** Its files were on our disk. Two earlier programs of ours loaded them and cut them off at minute 10. Nobody measured anything in them. **We have seen the published way of the whale for all 25 minutes,** it is the judge. So we know that the whale swims north by some 1.3 km, turns east first and then stays near 10.5 km, and stays 600 to 900 m deep. No number of the program was set by that.

## The judge

The way of the whale in Figure 1 of the overview, read off by its pixels ([published.py](published.py), [published.csv](published.csv), made before the test). A moment is the middle of a window: 615, 635 … 1,475 s. We take the marks of White and others (red, on top of the others) within 8 s of the moment, and where they have none those of Nosal and Frazer. For the depth we take the shallowest and the deepest of the four teams, because they differ by some 100 m.

**This judge heard the same microphones,** J and the fifth one besides, with other programs made by other people. It is no tag on the whale. On the map three teams lie within some 50 m of each other, and Morrissey and others some 100 m beside them.

## The ways to place the whale

All get the same two lists for each microphone.

- **Peaks**, as in the published program of T-1254 ([bahamas.py](../adeon/bahamas.py)): sound from 3 to 15 kHz, squared, smoothed below 400 Hz, 10 dB or more over the middle of its second, 20 ms or more apart.
- **Lines of surface echoes** ([ear.py](ear.py), the ear of our branch [measured-whales](https://github.com/Tenischev/whales2human/tree/measured-whales), unchanged). A click is the loudest quarter of a millisecond within 4 ms, 14 dB or more over the middle of its second, from 3 to 20 kHz. After every click the level in each ms up to 1.6 s, 40 dB at most, less the mean level around it (4 to 14 ms before, 6 to 19 ms after). What lies under a click 3 dB louder than ours is left out. The values are added in columns of 5 s and three neighbouring ms, divided by the root of their number, 2.5 at most either way. A line is a minute with one delay from 25 ms on and one steady drift from −1 to 1 ms a second. Its score is the sum over its columns divided by the root of their number, 7 or more, the best first, none within 25 s and 12 ms along a better one. A click belongs to it if the energy at the echo's place (1 ms before to 4 ms after) is twice that just before (13 to 3 ms before). Twelve wrong places, 17 to 63 ms beside, tell the share that belongs by chance. A line needs 8 true clicks, and half of its clicks have to be true.

**1. The usual way, full sound** (`straight()` in [ears.py](ears.py)). Windows of 30 s, one every 20 s. For each pair of microphones we count the differences of time up to 8.5 s in bins of 10 ms, smoothed over seven bins, in units of chance: count less the expected one, divided by the root of the expected one plus one half, from −1.5 to 10. On a grid of 50 m, 3 km beyond the microphones, we add up the pairs with sound at 1,495 m/s, the speed of T-1254. The fifteen best places, 250 m or more apart, go on. The best way through the windows is that with the largest sum of scores. From every score we first take off that of poor places: the mean of the poorer half of the fifteen, the middle over all windows. A place may be at most 2.5 m/s and 60 m from the last one, in depth 2.5 m/s and 240 m. Up to five windows may be left out, each costs 2. Every 200 m from window to window on the map cost 1, and every 400 m of depth. **Twice:** the depth is searched from 100 to 1,400 m, and then each place is moved to where the pairs agree best (bell curves of 20, 8 and 4 ms). Or the depth is told, 700 m, the middle of what the four teams found. That helps this way, because three microphones cannot find it.

**2. The usual way, echoes taken out.** The same with a shorter list: a peak within 4 ms of the place of an echo, by the lines of its own microphone, is left out.

**3. Echoes as ears** (`whales()` in ears.py). It needs no depth.

1. A line of echoes at one microphone is a group of clicks of one whale. For each place on the grid the delay of the echo gives the depth of the whale, with sound at 1,495 m/s on the straight way and 1,514 m/s over the surface. Both speeds are those of measured-whales. The sea there is warm at the top, so sound that goes up first is faster.
2. The place says when the same clicks and their echoes reach the other microphones. We count how many do, within 35 ms, and take the logarithm of the likelihood against chance, for each other ear, never below zero. The six best places, 300 m or more apart, are moved to where the times fit best: bell curves of 12, 6 and 4 ms, and the delay of the line itself within 4 ms.
3. The best way through the places of all lines is that with the largest sum of scores, each less 8. Two lines of one microphone on it are 14 s or more apart. Pauses are 150 s at most. A place is at most 2.5 m/s and 60 m away on the map, 2 m/s and 40 m in depth. More than 1.5 m/s costs half the square of the excess over 20 m, in depth more than 1 m/s half the square over 15 m.
4. A smooth way, with a knot every 30 s, starts from straight lines through the places of 50 s before and after (bell curve of 25 s, scores up to 200 as weights). It is fitted by least squares to all arrivals of all clicks of these lines at all ears, within 30, 15, 8, 5 and 4 ms, three rounds each, near ones count more (one less the square of the share of the window). Changes of speed from knot to knot cost in units of .02 m/s². All arrivals of one ear between two knots count together as one measurement of 1.5 ms.
5. The lines of a found whale are taken out, also those that come within 12 ms of its own echo, and all peaks that meet arrivals at two or more other ears within 8 ms when they are moved back to it. Then the next whale is looked for, down to a score of 400. **The way with the best score is the one that counts.**

A moment is placed if five or more arrivals at other ears belong to clicks made within 15 s of it. In the usual way a moment is placed if its window is on the way.

**4. The same with mended numbers.** The given places of the microphones and the clocks of the two recorders may be a little wrong. On the practice, with all four microphones, we let the fit of step 4 also move the speed over the surface and the delay of each microphone, in units of 6 ms (9 m). It found 1,515.8 m/s, and G 7.1 ms early, H 3.6, I 6.3 ms late, J 2.9 ms early ([numbers.csv](numbers.csv)). **These numbers are fixed now and used for the test.**

## The rules

For microphones G, H and I, minutes 10 to 25. How far off: the distance on the map between a way and the published one, the middle over its placed moments.

1. **Echoes as ears place the whale with three microphones.** *Held:* 100 m or less, and 80 of 100 moments with a published place are placed. Else not held.
2. **Better than the usual way.** *Held:* the usual way with the full sound, in the better one of its two versions, is two times as far off or more. Else not held.
3. **The whale can mend the numbers.** *Held:* with the mended numbers we are two thirds as far off or less. Else not held.
4. **The depth is right.** *Held:* with the numbers as they were, 80 of 100 moments lie between the shallowest and the deepest of the four teams, with 20 m of room on both sides. Else not held.

One whale, fifteen minutes: these are verdicts about this case. Its moments are not independent, so there are no limits of error on them, and we show every moment.

We will also show, without a verdict: the usual way with the echoes taken out, in both versions. Two microphones of the three, where echoes leave two places that are mirror images, so we tell the side. When the clicks then reach the third microphone, which had no part in it.

## What practice says

[The whole output](practice.txt), [every place](places_practice.csv), [the peaks](arrivals_practice.csv) and [lines](lines_practice.csv).

| Microphones | Full sound, depth searched | Full sound, depth told | Echoes out, depth searched | Echoes out, depth told | Echoes as ears | With mended numbers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| G, H, I and J | 311 m | 19 m | 12 m | 21 m | **15 m** | 11 m |
| **G, H, I** | 737 m, 8 of 29 moments | 1,490 m | 1,569 m | 78 m | **63 m** | 12 m |
| G, I, J | 1,026 m, 4 moments | 1,175 m | 445 m | 61 m | **26 m** | 12 m |
| H, I, J | 306 m | 22 m | 24 m | 23 m | **15 m** | 11 m |
| G, H, J (on one line) | 734 m | 2,888 m | 630 m | 129 m | **136 m** | 437 m |

*How to read it:* the middle distance from the published way over ten minutes. The program was made on this sound, so this is no test.

- **With all four microphones the full sound gives a smooth way that is 311 m off and 180 m too deep.** With four microphones three differences of time fix three numbers. So any mix of clicks and echoes fits some place exactly, and a smooth way is no proof.
- The mended numbers were learned on the same ten minutes. Learned on one half and used on the other, G, H and I are 23 and 12 m off instead of 69 and 57.
- G, H and J stand nearly on one line. Then a place and its mirror image fit almost alike. This does not concern the test.
- Slid against each other by 40 s or more, eight times, G, H and I give ways with a score of 20 at most. In truth it is 13,042.

We expect all four rules to hold. The third one is the least sure: the whale swims away from G, so the same small errors of the microphones may do more or less harm than before.

## What could fool us

| What else could make it look good | What we do about it |
| --- | --- |
| **We know the published way** | The program does not get it. All its numbers are above |
| **The judge makes the same mistake,** because it heard the same microphones | It had five of them for ten minutes, and other programs. A mistake shared by four teams would stay hidden. We say so |
| **The usual way is made weak on purpose** | It is told the depth, it gets the better of two versions, and with H, I, J it was as good as ours |
| **A whale clicks evenly,** so a wrong click of the row can fit | The slid recordings hold this, too |
| **One whale is easy** | True. Several whales at once are shown on the page from the day of T-1254, a sound that we know. That is no test |

## Commands

```sh
python3 count.py hear FOLDER practice && python3 count.py learn          # tables of the practice, mended numbers
python3 count.py practice > practice.txt; python3 count.py chance practice >> practice.txt; python3 count.py halves >> practice.txt
python3 count.py hear FOLDER test && python3 count.py test > test.txt; python3 count.py chance test >> test.txt
```

FOLDER holds the files of [recordings.csv](recordings.csv), from the archive of NOAA (`gs://noaa-passive-bioacoustic/dclde/2005/dclde_2005/data`). Python 3.12, numpy, scipy, numba.

*Note of 09:34 UTC, 27 December 2026, after the count, in answer to a [review](https://github.com/DenisSergeevitch/whales2human/pull/3786#pullrequestreview-6520359812) by @siriusfreak. No rule and no verdict changes. Four things above are wrong or left out.*

1. *"Nobody measured anything in them" is wrong. On the same morning our T-3251 had practised on all 25 minutes at G, H and I. Its echo finder ran over them, and a first look had fitted places of the whale to echoes and arrival times every 10 s. The programs that place the whale here were made on minutes 0 to 10, and no number of them was set by the test minutes. But the echo finder comes from T-3251 with its numbers. So this is a test with rules fixed in advance, on sound that we knew ([what had been done](details.md#what-we-had-done-with-this-sound-before)).*
2. *"On the map three teams lie within some 50 m of each other" is wrong for the moments of the test. The middle distances between two teams are 64 to 225 m. So rule 1, with its 100 m, and rule 3 hang on the team that judges. With White and others both hold. Rule 1 does not hold with Nosal and Frazer or with Morrissey and others alone, rule 3 with none of the other three. Rule 2 holds with each of the four ([how sure is the judge?](details.md#how-sure-is-the-judge)).*
3. *The judge's marks "within 8 s of the moment": our reading of the figure wanted eight pixels of a mark, and this plan does not say so. Three moments therefore took the mark of the second team, 895, 1,195 and 1,415 s. With the first team's mark in the row 5 s before, the first two are 63 and 86 m off instead of 788 and 163, the third has no place with echoes as ears, and all four rules hold.*
4. *The whale swims south, not north. The archive gives the north values with a minus sign, and we had left it away. No distance changes.*
