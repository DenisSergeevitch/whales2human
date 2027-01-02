# Details: with echoes as extra ears

What stands behind the [page](../../discoveries/echo-ears.md) and would make it too long: every moment, every whale, every line of echoes, every set of microphones, and how we tried to break it. 26 December 2026, @Tenischev with Claude Code (Claude Opus 5.6). [Plan](plan.md) · [Replay](../README.md#every-microphone-has-two-ears)

## Every moment

The whale swims south for 15 minutes. These are all the moments that need a word ([every place](places_test.csv), [output](test.txt)).

- **Four moments have no place,** the last ones, from minute 23.5 on. There the recording of microphone H lost one second of sound. We noticed it because the program said that a second whale appears just there. Up to 1,395.7 s of its file every click of G reaches H on time. Three clicks, due from 1,398.0 to 1,399.4 s, come .62 s too early, and all later ones 1.00 s. So .615 and .385 s of sound are missing at two places. With them put back, and nothing else changed, there is one whale only, and 43 of the 44 moments have a place. All four rules hold again: 52 m, the usual way 1,255 m, with the mended numbers 20 m, the depth right in 100 of 100. We did this after the count ([output](after.txt), [every place](places_filled.csv)).
- **Two moments are far off because of how we read the judge,** 788 m at 895 s and 163 m at 1,195 s. The plan takes a mark of White and others within 8 s of the moment. At both moments there is one, 4 to 7 s before, half hidden under a green square of Giraudet and Glotin. But our reading of the figure ([published.py](published.py)) wanted eight pixels of a mark, which the plan does not say. It found fewer and asked Nosal and Frazer, and at 895 s it took a tick of the axis for their mark. (The same at 1,415 s, where echoes as ears have no place.) **By the plan's own words,** with the mark of White and others that stands 5 s before, the two moments are 63 and 86 m off. With the few pixels themselves it is 69 and 97 m. The middle distances are then 54 m for echoes as ears, 21 m with the mended numbers, 1,262 and 1,406 m for the full sound, 1,174 and 258 m with the echoes taken out, and all four rules hold ([output](after.txt), *teams*). @siriusfreak found this. The tables and the picture keep the first count.
- **All other 38 moments lie within 67 m.**
- **A third of what sounds like a click is an echo,** or more, because these are only the echoes that the program found: 667 of 2,045 peaks at G, 406 of 1,285 at H, 412 of 1,278 at I.

**A second, very simple program says the same.** It knows no lines, no ways and no whales. For each moment by itself it tries every place, 50 m apart. A peak at G gives points if three or more of the other five ears heard something at the time that the place asks for, and the place with the most points wins. It is 53 m off in the middle of all 44 moments, and 33 of them lie within 100 m. With the lost second put back 37 do, with the mended numbers 41. So the gain comes from asking six ears together, and not from our fine print ([simple.py](simple.py), [output](simple.txt)). **But the ears must agree on the same click.** Our first version of this program gave a point for every ear that knew something, each by itself. Then mixtures of clicks and echoes win, 1,208 m off, and only 14 moments lie within 100 m.

**With two microphones** and their echoes a whale has two possible places, mirror images of each other. If we tell the side, G and H place it 86 m off, G and I 87 m, H and I 347 m. The third microphone had no part in it, so it can check these places. At the times that they ask for, shifted by 20 to 49 ms, it hears 19, 31 and 19 of 100 clicks, and 11, 17 and 13 of 100 of their echoes. If its clock is shifted by whole seconds it hears 3 or 4 in the middle. The most is then 7, and at G once 18, because the whale clicks every .9 s and a clock that is 1 s off meets the next click ([output](after.txt)). In [test.txt](test.txt) the echoes at H and I seem to come 211 and 360 ms too early. There our program looked so far to both sides that it met the click itself.

## How sure is the judge?

**The four published ways differ by more than our 54 m.** At the moments of the test the middle distances between two teams are 64 m (White and Giraudet, only 2 common moments), 90 m (White and Nosal), 127 m (Giraudet and Morrissey, 4 moments), 145 m (White and Morrissey) and 225 m (Morrissey and Nosal). The sixth pair, Giraudet and Nosal, has two common moments, and one of them is the misread tick: 428 m. The plan had said that three of the teams lie within some 50 m of each other. At these moments that is wrong.

- **Why they differ.** Each team took another speed of sound, says the [overview](https://doi.org/10.1016/j.apacoust.2006.05.013), and it explains with that why the way of Morrissey and others lies some 100 m beside the rest. All four used the same microphones, with the same given places and clocks.
- **What hangs on it.** From White and others, the first in our plan, we are 53 m off, from Giraudet and Glotin 40 m, from Nosal and Frazer 101 m, from Morrissey and others 137 m. With one of the last two alone rule 1 would have missed its 100 m. Rule 3 holds with White and others only: the mended numbers bring us from 53 to 20 m there, but from 40 to 37, from 101 to 95 and from 137 to 132 m with the others. Rule 2 holds with each of them, 9 to 34 times ([output](after.txt), *teams*).
- **A shift is enough.** @abarsegov [counted](https://github.com/DenisSergeevitch/whales2human/pull/3786#issuecomment-8113251751) what a judge does that lies aside as a whole. From 16 m on in the worst direction rule 3 is lost, from 26 m on the mended numbers are no better at all ([output](after.txt), *motion*).
- **Hidden marks.** In the figure the marks of White and others lie on top. Of the 44 moments we can read Giraudet and Glotin at 4, Nosal and Frazer at 32. Which ones we can read may shift our distances from these teams.

So the comparison of the ways to place the whale stands with every judge. How near to the true place the 54 m are, this figure cannot tell.

**A recount by @siriusfreak** with programs of their own, from the plan and our tables ([review](https://github.com/DenisSergeevitch/whales2human/pull/3786#pullrequestreview-6520359812)): 47 to 55 m for echoes as ears, 20 to 21 m with the mended numbers, 1,224 to 1,264 m and about 1,400 m for the full sound, 256 to 268 m with the echoes taken out and the depth told. The peaks taken out as echoes are the same, 667, 406 and 412. Two things came out otherwise. The number of moments with a place hangs on how places are joined to a way. And with the echoes taken out and the depth searched it is 1,570 to 1,595 m instead of our 1,208, because theirs has no last step that moves each place to its best point.

## What we had done with this sound before

The plan says of the test minutes: "Nobody measured anything in them." **That is wrong,** and we had repeated it on the page and in the description until 27 December. All of it is from 26 December, before the plan of 07:07 UTC, in our work on [T-3251](../../theories/current/measured-whales.md), whose practice day is all 25 minutes at G, H and I and ten at J:

- **A first look, 04:03 to 04:14 UTC.** We counted the clicks of every minute, followed the delays of the surface echoes and the differences of arrival times from minute 0 to 25, and fitted a place of the whale to them every 10 s. That was to learn which file belongs to which microphone and which speed of sound fits. None of it was published. As far as our files tell, we did not hold these places against the published way.
- **The echo finder of T-3251** ran over all 25 minutes, and 45 made-up crowds were mixed from pieces of them ([practice.py](../measured-whales/practice.py), [what was kept](../measured-whales/practice/scenes.csv)).
- **What went from there into this test:** the echo finder with all its numbers. So these minutes may have had a part in how well it hears. The speed over the surface, 1,514 m/s, comes from minutes 0 to 10 and from 25 March ([depth.py](../measured-whales/depth.py)).
- **What did not:** the programs and numbers that place the whale ([ears.py](ears.py), [numbers.csv](numbers.csv)) were made on minutes 0 to 10, and those programs cut the files off there.

So the rules were fixed before the count, but the sound was known to us. A test on sound that nobody has touched needs a second place.

## Four whales

The sound of 25 March 2002, with five microphones.

**How to read the table.** Each row is one whale. The last two columns say how far others put it from our way on the map, the middle one of all common moments. The letters in brackets are the names of the same whales in [#3251](https://github.com/DenisSergeevitch/whales2human/pull/3251).

| Whale | Heard, s | Clicks | Depth, m | Speed, m/s | Track of the Toulon team | Tracker of T-1254 |
| --- | --- | ---: | --- | ---: | --- | --- |
| 1 (S) | 14 to 1,060 | 1,183 | 603 to 664 | 1.0 | number 1, 14 m | 12 m, 36 places |
| 2 (R) | 64 to 1,180 | 1,546 | 756 to 1,107 | .9 | number 5, 33 m | 22 m, 24 places |
| 3 (P) | 14 to 1,084 | 1,060 | 660 to 829 | 1.0 | number 3, 13 m | 20 m, 25 places in two pieces |
| 4 (Q) | 15 to 540 | 485 | 654 to 715 | 1.4 | number 4, 19 m | 15 m, 4 places |

- **There are four whales and not five.** They have scores of 7,185, 3,240, 2,523 and 715. We looked on for others down to a score of 40 and found none.
- **Three programs made by three teams agree on the map, but not in depth.** The Toulon tracks are 116 to 295 m shallower than ours, the tracker of T-1254 is 21 to 131 m deeper. Straight clicks say little about the depth of a whale if all microphones lie on the ground. The echo says it best.
- **They swim the same way,** as T-1254 had found with three of them. All four together: mean cosine of the angles between their courses +.95, and random courses are that much alike in 2 of 1,000 cases.
- **Six of the 89 grey circles beside a whale lie 139 to 554 m off its line.** In each of them two microphones or more disagree with the straight clicks of that whale by 90 ms or more ([list](after.txt)).
- **In one stretch our own way is probably wrong.** Whale 3 has no line of echoes between second 234 and 323, and there our way goes down to 890 m. Two lines at A, which our program gave to nobody, would mean 746 m and 777 m, where we have 809 m and 885 m ([both rows](left.csv)).

## The second track of the Toulon team

The Toulon team shows five tracks. For the second one, from 688 to 947 s, we find no whale. It runs 200 m beside whale 1 and 495 m above it.

**It is whale 1 once more.** The team used the microphones A, B, C and F. We took the three whales that were heard at that time and every mixture of their straight clicks and echoes at these four, 48 in all, and asked which one gives the differences of time of that track. One fits to 14 ms: **the echo of whale 1 at A, with its straight clicks at B, C and F.** The next one is 144 ms off. The other four tracks fit the straight clicks of whales 1, 3, 4 and 2, to 15 to 36 ms. If we place that mixture as if it were four straight clicks, a smooth way comes out, 120 to 170 m deep, with 1.7 m/s in the middle. It runs 17 m beside the published track.

**Does another whale click there on its own?** @lwroo asked this [on the pull request](https://github.com/DenisSergeevitch/whales2human/pull/3786#issuecomment-8113211195). Then B would hear clicks that are not those of whale 1, and A, C and F would hear the same ones at the differences of time that the place asks for. In the time of the track B hears 285 things that are not a straight click of whale 1. For 3 of them two or three of A, C and F hear something within 12 ms of the time due. By chance it is 4, the mean of 300 tries with these three moved in time. Within 25 ms it is 8, and 14 by chance. For whales 1, 2 and 3 at their own places the same count gives 108 of 234, 63 of 88 and 33 of 59. So nothing there clicks on its own ([output](after.txt), *mixture*). @siriusfreak made the mixture again from our ways, to .4 m, and a search of their own with five microphones finds no source there, either. A quieter whale that the programs miss cannot be ruled out.

**What microphone E can say, and a slip of ours.** If the clicks of whale 1 came from the place of the track, E would hear each of the 298 a second time, 307 ms after the click itself. It hears something then in 3 of 100 cases, and the click itself in 85. Beside that time it is 3 to 6 of 100, so 3 is nothing. Until 27 December we had written "less than beside it (12)". One of the eight times beside it, 310 ms earlier, falls back on the click of whale 1 in 76 of 100 cases, and two later ones do so now and then. @lwroo found that. And E is no ear without a part in it: the way and the click times of whale 1 were found with E, too.

**A report of the US Navy counts four, too.** Baggenstoss (2010) sorted the clicks of this very sound with another method, and ten attempts gave the same four whales. The page of the Toulon team itself speaks of "four whales" in its demonstration, as @vezmenov had noted. And the team warns in its paper that echoes can bring additional tracks at one step of its method. We have not found it said that this track is one. We have not asked them.

**The two false tracks of T-1254's tracker are whale 1, too.** Nine places from 315 to 655 s are its straight clicks at B, C and F alone, to 4 ms. These three microphones stand on one line, and the place is the mirror image of the whale. A and E would have to hear it 3.6 s away from when they do. Three places from 655 to 695 s are its clicks at A, B and E alone, to 13 ms. (The finding of T-1254 rests on whales 1, 2 and 3 and stands. We had seen the first of the two doubles in #3251.)

## Every line of echoes

25 March gives 234 lines of echoes at five microphones, the test 83 at three (with the lost second put back). 199 and 77 of them are the surface echo of a whale at its place. What are the other 41? ([Every one of them](left.csv))

| What we take them for | 25 March | The test | In plain words |
| --- | ---: | ---: | --- |
| an echo, read beside its top | 20 | 0 | the delay is 12 to 37 ms beside that of a whale, in 15 of 20 cases too short. The hump is broad and faint, and the program sat down on its side |
| the whale's next click | 6 | 3 | a whale that clicks evenly makes a line, too |
| a click of another whale | 7 | 0 | two whales in step for a while |
| unknown | 2 | 3 | one of them is probably whale 3, in the stretch where our way goes too deep |
| **All** | **35** | **6** | |

None of them became a whale, because the other microphones did not confirm it.

## Fewer microphones

The whales of 25 March once more, with all five sets of four microphones and all ten sets of three. The measure is our own way with all five.

**How to read the table.** *Placed:* of 100 moments of a whale, how many have a place within 100 m of that way. It is the mean of all four whales and all sets. *False:* of 100 minutes of ways that a program draws, how many lie 300 m or more from every whale.

| Way | Four microphones: placed | false | Three microphones: placed | false | In plain words |
| --- | ---: | ---: | ---: | ---: | --- |
| **Echoes as ears** | **68** | **10** | 23 | 27 | with four microphones the best of all, with three poor |
| Usual way, full sound, as published | 41 | 25 | 6 | 31 | it was made for five microphones |
| Usual way, full sound, as many points from each pair | 51 | 39 | 16 | 75 | it finds more, and more that is false |
| Usual way, echoes taken out, as published | 47 | 18 | 8 | 39 | clean sound helps a little |
| Usual way, echoes taken out, as many points from each pair | 51 | 45 | 18 | 76 | or not at all |

The usual way is again the tracker of T-1254. It wants 16 points for a place, a sum over all pairs of microphones. Five microphones have ten pairs, four have six, three have three. So we ran it as it is, and once more with as many points from each pair as with five. With all five it places 52 of 100 moments with the full sound and 59 with the echoes taken out, and 23 and 25 of 100 minutes are false.

Taking out the echoes does not end the trouble with several whales. The clicks of the other whales are still there, and both false tracks above are straight clicks. [Every set and every whale](after.txt).

## The echo

Our ear asks whether the 5 ms around the time due are twice as strong as the 10 ms just before. It was built for a copy of the click. So we looked at what really comes at that time, after each click of a whale whose place we know ([shape.py](shape.py), [output](shape.txt), [every pair](seen.csv), [every curve](shape.csv)).

![Left: curves of loudness over time. The grey curve of the straight click is narrow, the blue one of the echo rises before the time due and falls slowly over 30 ms. Right: 27 rows, in each the blue dot stands to the right of the orange one](echo.png)

*How to read it: left the mean loudness of a click (grey) and of its echo off the surface (blue), in thousandths of a second (ms) from the time due. Thin lines are the 27 pairs of a whale and a microphone. Right the same pairs: after how many of 100 clicks our program sees the echo (orange), and how many it is if it looks for the hump (blue).*

- **The echo begins early and fades slowly.** In the test it reaches half of its height 5 to 6 ms before its top and falls below it 13 to 25 ms after. At H nine tenths of the energy of a straight click are over after 7 ms, and of its echo after 28 ms. The surface is no mirror. Waves beside the shortest way send a piece of the click down, too, and these pieces come later.
- **So our ear took one part of the echo and compared it with another part of the same echo.** That is why it saw so few.

| Of 100 clicks, after how many is the echo seen? | One whale, minutes 0 to 10 | The same whale in the test | Four whales at once |
| --- | ---: | ---: | ---: |
| Our ear so far | 45 | 73 | 31 |
| The loudest quarter of a millisecond | 91 | 99 | 38 |
| **The hump** | 81 | 98 | **48** |

*How to read it: the mean over the microphones, on 25 March also over the whales. Each sign is set so that it sees something in 5 of 100 cases where nothing is due, and these 5 are taken off.*

- **The hump** rises by a factor of e in 2 ms and falls by it in 12 ms. We read it off minutes 0 to 10, so the test and 25 March had no part in its shape. It sees more than our ear so far in each of the 27 pairs. If a whale is alone, already the loudest moment does it. With four whales at once the hump is better than that, too, in 18 of 20 pairs.
- **It tells the time of a single echo better, too.** Around the time due it scatters by 1.5 to 4.4 ms, the loudest moment by 3.7 to 5.9, for the one whale at each of its seven microphones and times.
- **The ways on the page do not use the hump yet.** They come from the ear of the plan. We only tried to take out more: with all peaks gone from 10 ms before to 25 ms after an echo the cleaned sound is as far off as before, 258 m ([output](after.txt)).
- **The speed over the surface,** 1,514 m/s here and in #3251, belongs to the loudest moment of the echo, not to its first faint beginning.

**The odd curves in the picture.** One thin blue line rises some 10 ms before all others: that is the whale of 30 March at G in the first ten minutes, when it swam nearly above it. There a few metres of error in the place of a microphone count most, and G hears everything some 7 ms early, as the [mended numbers](numbers.csv) say. The last ones to rise belong to the farthest whales, 7 to 8.5 km from B, where the echo is hardly louder than the noise.

## How we tried to break it

| What else could make it look good | What we found |
| --- | --- |
| The program finds a whale in any noise | the three recordings of the test slid against each other by 40 s or more, eight times: the best ways have a score of 34 at most. In truth it is 16,444 |
| We knew the published way | yes, we had seen it before the test, and we had worked on the sound, too ([what we had done](#what-we-had-done-with-this-sound-before)). The program does not get the published way. All its numbers stand in the plan, and the plan was public before the count |
| The usual way was made weak | it is told the depth, and the better one of two versions counts. For four whales we used the published tracker of T-1254, unchanged |
| The numbers of the program were tuned | they were, on ten other minutes of the same whale. The simple program has a handful of numbers and says the same |
| The judge heard the same microphones | true. A mistake shared by four teams would stay hidden, for example in the speed of sound |
| Our ways of 25 March are only our own | two other teams' programs put the same four whales within 12 to 33 m |

## What it does not show

- **That it works elsewhere.** One range off the Bahamas, two days, five whales. The sea there is deep and quiet, the microphones lie on the ground, and the whales swim .8 to 8.5 km away.
- **That it works for calls.** All of this is hunting clicks. A call is short, and a line of echoes needs a minute.
- **The true place.** No whale carried a tag. The judge is what one of four teams found in the same recordings, read from a figure by its pixels (5 m to the east and 11 m to the north each). The four differ by more than our 54 m.
- **Anything about four whales by a planned test.** All of 25 March, the lost second, the simple program and the shape of the echo came after the count or on known sound.
- **What the whales do.** It is about hearing, not about meaning.

## How it was checked

- **The plan was public first,** with all rules, all programs and the mended numbers ([version](https://github.com/Tenischev/whales2human/blob/2907cf963/experiments/echo-ears/plan.md)). Then the test was counted ([version](https://github.com/Tenischev/whales2human/tree/21102a4d5/experiments/echo-ears)). GitHub keeps the times of all pushes, by its own clock: `gh api "repos/Tenischev/whales2human/activity?ref=refs/heads/echo-ears"` gives 2026-12-26T07:07:47Z for the first commit and 07:08:50Z for the second. The program needs no more than that minute. By the clock of our computer the peaks and lines of the test were written at 07:08:05 and every place at 07:08:24.
- **The sound was known to us** ([above](#what-we-had-done-with-this-sound-before)), and we had seen the published way.
- **The places of the microphones** are those of the archive (`Monaco2005_hyd_XYZ.xls`, SHA-256 `369ba6f6dcaed05d2f0ab60990815867ab186cd15ab5c9e4910bc699f2f2694e`), the 2.3395 s between the two recorders are from the overview. The archive gives the north values of 30 March with a minus sign. Our programs and tables leave the sign away. That changes no distance. But until 27 December our map stood on its head, and we wrote that the whale swims north. It swims south.
- **Every number can be made again without any sound,** from the tables here ([Replay](../../experiments/README.md#every-microphone-has-two-ears)). All outputs were made anew in a fresh copy on 26 December. Only the shape of the echo needs the recordings.
- **SHA-256** of all 37 sound files and of the paper with the judge's figure: [recordings.csv](recordings.csv).
- **The tables of the Toulon team** we read in a browser and noted to the metre. They may not be copied, so we give [distances and times](beside.csv) and none of their places.
- **Claude Code wrote the plan, the programs and this page.** The goal and the idea of the spread-out echo are @Tenischev's. No person has checked the programs.

## Who did this before

- **The surface echo as a second ear** is not new. Nosal and Frazer (2006) followed the whale of 30 March by the delays of its surface echo at several microphones, and Thode (2004) followed whales with a towed line that way. New here is that it is counted against the usual way with fewer and fewer microphones, and with several whales at once.
- **Keeping echoes out.** Giraudet and Glotin (2006) left out differences of time that belong to echoes, White and others (2006) knew echoes by how long they ring on, and Baggenstoss (2010, 2011) built a method for it.
- **The same recordings.** Morrissey and others (2006) placed the whales of both days. Of 25 March they write that several animals click, and give no number. Glotin, Caudal and Giraudet (2008) give the five tracks. Watkins and others (2026) have a new method for several whales on this range. We know that paper only by its entry in our [sources](../../SOURCES.md#s1575r-autec-ray-tracing).
- **In this project:** the tracker of @abarsegov ([T-1254](../../discoveries/shared-course.md)), the echoes at one microphone by @vezmenov ([T02](../../theories/current/bahamas-echo.md)), the check of an echo on a tag by @crimeacs ([T-2800](../../theories/current/echo-direction.md)), the question of @eugeneasib where a straight click and its echo can both come from ([T-2591](../../theories/current/echo-image-constraint.md)), and our own [T-3251](../../theories/current/measured-whales.md), which asks one microphone alone. It used the same recording of 25 March, so the four whales there are the same in both counts.
- **A third microphone as a check.** @eugeneasib asked for it on these two recordings, on the same morning ([#3313](https://github.com/DenisSergeevitch/whales2human/pull/3313)). There the first two microphones do without echoes. So they give no place, and the delays are learned in the half minute before. Of the pairs that G and H hear 9 of 100 reach I in time, with a shifted clock 4 in the middle and 7 at most. With echoes as ears it is 19, 3 and 6 at the same three microphones. The two counts are not made alike: ours covers the last 15 of the 25 minutes, and it lets the clock of I be off by one common shift, here 30 ms.

All of them with links in [SOURCES.md](../../SOURCES.md#smonaco-bahamas-workshop-recordings).
