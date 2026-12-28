# Details: two numbers for the ground

What stands behind the [page](../../discoveries/two-numbers.md) and would make it too long: every place, every control, the recorder's box, a reason for every recording far from its place, the books, and how we tried to break it. 27 December 2026, @Tenischev with Claude Code (Claude Opus 5.6). [Plan](plan.md) · [Replay](../README.md#two-numbers-for-the-ground)

## Every place

**How to read it.** *What comes back* is the energy of the ground's echo in decibels of the click: -20 dB is a hundredth, -30 dB a thousandth, and 3 dB more is twice as much. *The stretch* is the share of it that comes later than .15 ms after the first return. A recording counts once, with the middle of its whales, and no two recordings of a place are from the same day. The angle is taken out. In brackets stands the range of the middle if the recordings are drawn again. *Only with a late first return* leaves out every whale whose own second pulse could stand in the way ([why](#the-whales-own-second-pulse)). The last column is measured in the same way on the recordings of [T-2959](../../theories/current/seabed-copy.md).

| Place | Depth | Boxes | Recordings, whales | What comes back | The stretch | Only with a late first return | T-2959, earlier |
| --- | ---: | --- | ---: | ---: | ---: | --- | --- |
| S9 | 1,067 m | RH407 | 16, 38 | -17.7 dB (-20.6 to -17.0) | .86 (.79 to .91) | -21.2 dB, .86 (8 recordings) | -17.6 dB, .72 (7) |
| S3 moved | 1,375 m | RH405 and RH407 | 18, 47 | -18.1 dB (-19.7 to -17.1) | .89 (.88 to .92) | -19.6 dB, .84 (13 recordings) | -17.5 dB, .95 (15) |
| S1 moved | 2,148 m | RH401 | 14, 28 | -22.4 dB (-27.2 to -20.5) | .54 (.46 to .65) | -24.5 dB, .49 (11 recordings) | -25.7 dB, .50 (8) |
| S1 | 1,413 m | RH404 and RH406 | 12, 32 | -22.8 dB (-26.7 to -16.4) | .55 (.33 to .77) | -25.6 dB, .50 (5 recordings) | -18.6 dB, .66 (3) |
| S9 moved | 1,526 m | RH406 and RH411 | 22, 77 | -23.0 dB (-23.9 to -21.5) | .68 (.54 to .72) | -24.6 dB, .65 (21 recordings) | -21.9 dB, .90 (4) |
| S6 | 685 m | RH404 and RH408 | 5, 11 | -23.6 dB (-33.1 to -21.8) | .43 (.31 to .71) | -24.0 dB, .37 (1 recording) | -22.7 dB, .87 (8) |
| S7 | 440 m | RH405 and RH410 | 4, 8 | -26.4 dB (-29.7 to -18.0) | .67 (.34 to .86) | -23.1 dB, .65 (2 recordings) | none |
| S3 | 712 m | RH403 and RH409 | 6, 8 | -28.5 dB (-36.5 to -21.9) | .80 (.20 to .96) | none | -28.0 dB, .88 (3) |

- **S3 moved and S9 send back most,** in the new sound and in the earlier one, and late.
- **S3 and S7 are poorly known:** six and four recordings, eight whales each.
- Every whale stands in [whales.csv](whales.csv), its echo in steps of .05 ms in [courses.csv](courses.csv), every recording with its SHA-256 in [recordings.csv](recordings.csv). 264 whales could be measured, and 249 count: 10 have too much noise, and 5 have too many clicks that are cut off at the end of the recorder's scale.

## The count and its controls

The recordings are put in a row by one number. If one place gives the same number on other days, its recordings stand close together in this row. We measure how close, and then deal out the names of the places by lot, 20,000 times. *Chance* is the share of lots that stand as close or closer ([rules.txt](rules.txt)).

| Asked | What comes back | The stretch | In plain words |
| --- | ---: | ---: | --- |
| **The count of the plan**, 97 recordings | **.00005** | **.00005** | none of 20,000 lots does as well |
| Only the late energy, from .35 ms on | .00005 | | the late part belongs to the place |
| Only the first return, until .15 ms | .050 | | this is near to the number of T-2959, and it is not shown to belong to the place |
| Angle not taken out | .00005 | .00005 | |
| Noise taken out, too | .00025 | .00015 | it is not the noise |
| Loudness as well | .0003 | .00015 | nor how loud the whale is |
| Distance or depth of the whale as well | .0003 | .00005 | nor where it swims |
| All of these together, with the click's own length | .0021 | .00015 | |
| The angle taken out by five other curves, or against whales within 3 degrees | .0001 | .00005 | nor how we take out the angle. The worst of six |
| One recording a place in 30 days | .0012 and .0022 | .0017 and .0035 | nor whales that stay for days. Two ways to pick |
| Without the hours that we had opened for T-2975 | .0030 | .0002 | 58 recordings. With these hours alone .0074 and .0237 |
| Seventeen other limits on noise, cut clicks and minutes | .0005 | .0002 | the worst of them, with 4,000 lots |
| Without 5 lines that could be ships | .00005 | .00005 | [see below](#the-box-of-the-recorder) |
| Tracks that could be one animal twice, each counted once | .00005 | .00005 | 20 of the 249: at the same time in the same recording, echo at nearly the same delay |
| The stretch of a perfect copy of the same clicks taken off | | .00005 | nor that some whales click longer |
| A very simple second measure | .00005 | .0096 | all energy around the way, and the share of it in the best .35 ms |
| *Should show nothing:* the stretch of a perfect copy | | .053 | .03 everywhere. It hardly differs |
| *Should show nothing:* 14.5 to 19 ms, where the ground cannot answer | .15 | | -35.5 dB in the middle, and no places |
| *Should show nothing:* 3 to 3.6 ms before the ground can answer | .83 and .47 | | -38 dB in the middle, the least that we can tell |

**How far apart?** Two recordings of one place differ by 2.9 dB and .14, two of different places by 5.0 dB and .24. About a quarter of all scatter goes with the place (25 of 100 for both numbers, range 0 to 58). So a single recording says little about its place: its number lies within 11 dB and .50 of the true middle, five recordings within 3.7 dB and .18, ten within 2.3 dB and .12 ([after.txt](after.txt)).

**A guess for a new recording** is off by 2.7 dB if one knows its place and by 3.4 dB if not, for the stretch by .13 and .20.

**Time does not matter.** Recordings of one place up to 10 days apart differ by 2.90 dB, 10 to 60 days by 2.87, more than 60 days by 2.91. For the stretch it is .15, .15 and .14.

**The earlier recordings foretell the new ones** for the amount (order of seven places +.75, chance .033), not surely for the stretch (+.57, .10), and best for the late energy (+.96, .001).

## Two places carry the yes

The plan leaves out one place at a time, and the yes stays each time (at most .0022 and .0167, without S3 moved). **It did not think of leaving out two.** After the count we did ([later.txt](later.txt)):

| Left out | What comes back | The stretch | In plain words |
| --- | ---: | ---: | --- |
| S3 moved | .0018 | .017 | still a yes |
| S9 | .0005 | .00005 | still a yes |
| **S3 moved and S9** | **.46** | **.66** | **the other six cannot be told apart** |
| Any other two, the worst for each number | .0072 | .032 | S3 and S3 moved, S3 moved and S9 moved |

With only the whales whose first return comes late the same: without both places .73 and .48, without S3 moved alone .30 and .036.

## The whale's own second pulse

A sperm whale's click has an echo of its own, made inside its head. **The plan says that it comes at about 3 ms and is out of the way. That is wrong.** It comes 3.0 to 5.2 ms after the click in 80 of 100 whales, the longer the whale the later. In 54 of the 249 whales it stands in the window of the ground's echo in a third of the minutes or more. We saw it as a bright, steady stripe in the pictures of the recordings that lie far from their place.

So we counted again without them:

| Whales | What comes back | The stretch | First return alone |
| --- | ---: | ---: | ---: |
| all 249, 97 recordings | .00005 | .00005 | .050 |
| without those 54, 83 recordings | .00005 | .00005 | .0035 |
| first return at 6.5 ms or later, 140 whales, 61 recordings | .00005 | .00005 | .22 |
| other limits, 5.5 to 7.5 ms | .0016 | .0001 | .47 |

*The last row shows the worst of the four other limits.* S3 drops out wholly with a late first return: all its whales have their own pulse near.

## The cut at 22 degrees

@DenisSergeevitch asked in review which delay decides it. Two are in use, and the first version of this page did not say so:

| Delay | What it is | What it decides | In [whales.csv](whales.csv) |
| --- | --- | --- | --- |
| **followed** | the strongest return of the minute, the way that the program follows | the cut: only minutes with 5.0 ms or more, which is 22 degrees for a microphone 10 m above the ground, and three or more of them | `followed_ms`, `followed_angle` |
| **first return** | the earliest clear return once all minutes lie over each other. It comes at the same time or up to a third earlier, by one factor for all minutes of a whale | where the window of both numbers begins, and the angle that the count takes out | `delay_ms`, `angle` |

**After the shift to the first return 58 of the 249 whales lie below 22 degrees,** at 14.8 to 21.9, with 3.41 to 4.97 ms: 15 at S3 moved, 13 at S9, 12 at S1, 6 at S3, 5 at S6, 3 at S1 moved, 2 each at S7 and S9 moved. So the plan's sentence that the ground answers at 5 ms or later holds for the followed delay only. This matters, because the whale's own second pulse comes there: it stands in the window in 41 of these 58 and in 13 of the other 191.

| Which whales | Whales, recordings | What comes back | The stretch |
| --- | ---: | ---: | ---: |
| As counted, the cut asks the followed delay | 249, 97 | .00005 | .00005 |
| **The first return at 22 degrees or steeper** | 191, 80 | **.0001** | **.00015** |
| The same without S9 | 166, 68 | .00015 | .0001 |
| The same without S3 moved | 159, 64 | .039 | .071 |
| The same without both | 134, 52 | .71 | .43 |
| The cut asks the first return of every single minute, three or more left | 196, 82 | .00005 | .00025 |
| All whales, but the angle of the followed delay is taken out | 249, 97 | .00005 | .00005 |

**The answer stays, and it gets narrower:** with the stricter cut the yes needs S3 moved, while with all whales it stands without any one place ([later.txt](later.txt), part 14).

**Every minute behind the two numbers** is in [minutes.csv](minutes.csv), 1,798 minutes of the 264 whales that could be measured (@lwroo asked for it): both delays, the delay of the echo off the surface, the drift within the minute, whether the cut let it in, and what comes back in this minute alone. The mean of a whale's minutes, each weighted by 1 / noise squared, gives its two numbers.

## The box of the recorder

Each recorder is a box with a number, and the boxes moved from place to place. S9 had box RH407, S3 moved had RH405 and then RH407. So the two places that stand out share a box. **Could the box make the numbers?** The plan did not ask this. We saw it after the count.

| Box | Place | Recordings | What comes back | The stretch |
| --- | --- | ---: | ---: | ---: |
| RH407 | S9 | 16 | -17.7 dB | .86 |
| RH407 | S3 moved | 11 | -18.7 dB | .91 |
| RH405 | S3 moved | 7 | -17.4 dB | .88 |
| RH405 | S7 | 1 | -29.7 dB | .34 |
| RH406 | S1 | 8 | -22.2 dB | .48 |
| RH406 | S9 moved | 12 | -23.7 dB | .63 |
| RH404 | S1 | 4 | -23.0 dB | .62 |
| RH404 | S6 | 3 | -23.6 dB | .65 |

*The other six boxes stood at one place each ([later.txt](later.txt), part 4).*

**What speaks against the box:** at S3 moved two boxes give the same, RH405 in 2019 and RH407 in 2019 and 2020. With the earlier recordings added it is -18.2 and -18.4 dB, .91 and .92. So RH407 reads like RH405. If RH405 gives less at another place, neither of them is a box that always gives much.

**It did stand at another place, S7, but there was only one whale.** So we read 76 more hours of it, all that have a row of clicks of 18 dB or more in the table of [T-2666](../../discoveries/pace-hours-apart.md) ([box_hours.csv](box_hours.csv), 97 GB, [SHA-256](box_recordings.csv)). How we would judge them was public before ([plan](plan.md)).

**Most of what the program took for whales in them are probably ships.** It finds a whale by a line of echoes off the sea surface. When the whale swims, the delay of this line changes, by 23 of 100 for the middle whale of the test. In the further hours the lines stand still, or lie at whole multiples of one beat. On 27 August 2018 they lie at 135, 273, 411 and 548 ms for six minutes. That is a beat of 7.3 in a second, as the blades of a ship's propeller make it. We have not looked up a ship. 18 of the 23 lines are like that, [every line](box_beside.csv).

- **In the test 5 of 249 lines stand as still, and none lies at a multiple.** Without those 5 both rules hold as before (.00005 and .00005).
- **As announced:** at S7 the same box gives a stretch of .31, at S3 moved .88 (11 and 7 recordings, chance .0002). What comes back is -21.6 and -17.4 dB (chance .027).
- **But this compares ships with whales.** The three whales in these hours have their own second pulse in the way.

So the box alone does not make a click long. **That it is the ground and not the recorder rests on S3 moved, with its two boxes, and on [the course of the echo](#the-course-of-the-echo). For S9 it is not shown: one box only.**

## The course of the echo

The course is the energy in steps of .05 ms after the first return. Two courses are compared by their likeness, 1 is the same and 0 nothing in common.

**The plan asked:** is a new recording more like the earlier recordings of its own place than like those of other places? Yes, if we go by metres under the sea floor (likeness .27 against .11, none of 4,000 lots does as well), and less surely by time (.17 against .10, chance .021), in 93 recordings ([course.txt](course.txt)).

**After the count we asked whether it goes with the place or with the box** ([later.txt](later.txt)):

| Mean course of two recorders, by time | Pairs | Likeness | Chance |
| --- | ---: | ---: | ---: |
| One place, two recorders | 6 | +.65 | .0001 |
| All other pairs | 85 | +.25 | |
| One box, two places | 4 | +.27 | .54 |
| All other pairs | 87 | +.28 | |

By metres it is +.54 against +.24 for one place (chance .043) and +.25 against +.26 for one box. The first return sets the zero, so all courses are a little alike. Single recordings say the same: two boxes at one place +.17, one box at two places +.04.

**This is the best sign that the ground makes the numbers.** But we asked it after the count.

## Every recording far from its place

26 of 97 recordings lie more than 5.5 dB or .33 from the middle of their place. We looked at the echo of each. *Own second pulse* means that the whale's own pulse stands in the window. Each row says how far the recording is off.

| Place | Recording (UTC) | Whales | Off in what comes back | Off in the stretch | What we see there |
| --- | --- | ---: | ---: | ---: | --- |
| S1 | 2018-05-23 10:58 | 2 | -11.3 dB | -.13 | Two whales. For one nothing comes back at all, for the other very little |
| S1 | 2018-09-04 22:48 | 1 | -15.6 dB | +.39 | Nothing found where the ground should answer |
| S1 | 2018-09-19 00:54 | 2 | +6.6 dB | +.23 | Own second pulse, both whales (5.5 ms) |
| S1 | 2018-09-21 11:56 | 1 | +6.2 dB | -.31 | Own second pulse (4.2 ms) |
| S1 | 2018-09-24 12:57 | 3 | +9.1 dB | -.15 | Own second pulse, all three whales (5.0 to 5.2 ms) |
| S1 | 2018-12-30 18:18 | 1 | -6.8 dB | +.12 | One whale, 3 minutes, a weak echo |
| S1 | 2019-03-25 11:57 | 1 | +16.6 dB | -.37 | Own second pulse (6.3 ms). It was even taken for the ground, as it stands at the same delay |
| S1 moved | 2019-05-19 13:16 | 3 | -7.2 dB | -.03 | **No reason seen.** Three whales, all with a weak echo |
| S1 moved | 2019-08-01 00:51 | 1 | +0.1 dB | +.43 | One whale, 3 minutes, hardly followed (score 2.2, the least allowed is 2) |
| S1 moved | 2019-09-01 01:06 | 1 | -16.9 dB | -.50 | Nothing found where the ground should answer |
| S1 moved | 2019-10-02 07:20 | 1 | -8.3 dB | +.08 | One whale. Own second pulse in the way in a third of its minutes |
| S3 | 2018-07-01 14:10 | 2 | -4.9 dB | -.52 | Two whales. For one nothing comes back |
| S3 | 2018-07-13 15:15 | 2 | +8.5 dB | +.15 | Own second pulse, both whales (4.7 ms) |
| S3 | 2019-04-10 10:53 | 1 | -11.2 dB | -.67 | Nothing found where the ground should answer |
| S3 moved | 2020-02-29 19:40 | 1 | -9.7 dB | -.25 | One whale, 4 minutes, hardly followed (score 2.3) |
| S6 | 2019-05-30 15:23 | 3 | -9.4 dB | +.00 | Three whales. Own second pulse of one, very little from the other two |
| S7 | 2018-08-30 11:31 | 1 | -3.3 dB | -.33 | Own second pulse of the only whale (4.6 ms) |
| S7 | 2018-11-09 02:48 | 5 | +8.4 dB | +.19 | Five whales that agree. It is the middle of S7 that is unsure, with four recordings |
| S9 | 2018-12-07 22:24 | 4 | -5.7 dB | +.03 | **No reason seen.** Three whales with less, one with as much as usual |
| S9 | 2018-12-17 20:29 | 1 | +1.0 dB | -.66 | **No reason seen.** One whale, one strong and sharp echo without the later ones of S9. It moves with the whale |
| S9 | 2018-12-30 16:35 | 2 | +1.0 dB | -.70 | **No reason seen.** Two whales, the same strong and sharp echo. It moves, too. For one of them the own second pulse stands beside it |
| S9 | 2019-01-25 22:47 | 1 | -5.5 dB | +.13 | One whale, 11 minutes, less than usual |
| S9 | 2019-05-03 23:32 | 1 | -6.0 dB | -.18 | One whale, 4 minutes, hardly followed (score 2.4) |
| S9 moved | 2019-08-03 16:55 | 2 | +8.9 dB | -.18 | Own second pulse, both whales (5.3 and 5.5 ms) |
| S9 moved | 2020-01-12 16:45 | 3 | +7.0 dB | -.23 | **No reason seen.** Three whales, all with a strong and sharp echo |
| S9 moved | 2020-01-14 17:46 | 2 | -3.0 dB | -.38 | Two whales. Own second pulse of one, a sharp echo from the other |

**For 5 of the 26 we see no reason.** One guess: the echo comes from a spot 5 to 25 m from the microphone, on the side of the whale. If the ground differs from one side to the other, one microphone cannot tell. None of the 26 was left out of any count of the plan.

## What books expect of mud, sand and gravel

@Tenischev said: we should already know the two numbers for mud and sand. So we worked them out ([books.py](books.py), [output](books.txt), [table](books.csv)). A click comes from far away and meets a wide, flat ground without layers, the microphone hangs 10 m over it. What comes back has two parts:

- **From the skin.** The ground reflects as the handbook says for its grains ([equation.py](../seabed-copy/equation.py)). A rough skin throws the same sound to all sides, and what comes from beside the shortest way comes later.
- **From inside.** What goes into the ground is scattered there by grains, shells and burrows. It gets weaker on its way in and out, and it is late.

Density, speed of sound, loss and roughness by the size of the grains are those of [Sternlicht and de Moustier (2003)](../../SOURCES.md#sgroundecho-papers-on-the-echo-of-the-sea-floor), appendix A. How much is scattered inside is the least sure number. That paper takes .004 of the loss in dB, an older one takes half of it for sand. We show .001 and .004.

| Ground | From the skin alone | With the inside, .001 | With the inside, .004 | In plain words |
| --- | ---: | ---: | ---: | --- |
| gravel | -0.9 dB, .57 | -0.9 dB, .57 | -0.9 dB, .57 | much comes back, and long: the skin is rough |
| coarse sand | -0.9 dB, .37 | -0.9 dB, .37 | -0.9 dB, .37 |  |
| medium sand | -1.6 dB, .24 | -1.6 dB, .24 | -1.6 dB, .25 |  |
| fine sand | -6.2 dB, .22 | -6.1 dB, .23 | -6.0 dB, .25 | much, and short: a smooth, hard mirror |
| very fine sand | -12.0 dB, .13 | -11.9 dB, .15 | -11.4 dB, .23 |  |
| coarse silt | -17.7 dB, .07 | -17.2 dB, .17 | -16.0 dB, .36 |  |
| medium silt | -26.4 dB, .05 | -24.0 dB, .44 | -20.5 dB, .74 | **mud:** little, and long. Most of it goes in, and a part of that comes back late |
| fine silt | -27.5 dB, .05 | -25.1 dB, .46 | -21.5 dB, .76 |  |
| very fine silt | -28.7 dB, .05 | -26.1 dB, .47 | -22.5 dB, .77 |  |
| clay | -30.7 dB, .05 | -27.5 dB, .54 | -23.5 dB, .81 | mud |

*For sound that comes in at 30 degrees, as for the middle whale of the count. A perfect mirror has a stretch of about .05 here, as real clicks are not endlessly short. [books.txt](books.txt) has 45 and 70 degrees, too.*

**So the stretch has two causes, a rough skin or a soft ground.** The first number says which: gravel sends back a hundred times as much as mud. Jackson (1994) found the same in measured echoes of ship's sonars: over silt and clay most of the scattered sound came from inside, over sand the rough skin was enough.

**What this leaves out:** layers, slopes, stones, animals, gas, and a skin that is rougher or smoother than the handbook has it. At S9 the later sound comes in two humps 1.1 and 1.45 ms after the first return, as from layers. At S3 moved it comes evenly over the whole 2 ms.

## What maps and samples say

Looked up after the count, as the plan says. All sources stand in [SSEAFLOOR](../../SOURCES.md#sseafloor-known-sea-floor-at-the-recorders) and [SGROUNDECHO](../../SOURCES.md#sgroundecho-papers-on-the-echo-of-the-sea-floor).

- **World map of sediments** (Dutkiewicz and others 2015): clay at all eight places.
- **Samples within 25 km and at a like depth** (usSEABED, [ground.csv](../seabed-copy/ground.csv)): mud at six places, 33 sites in all, S3 moved with 7 and S9 with 11 of them. None for S1 moved, and we have not asked it for S7.
- **Cores.** The index of samples (IMLGS) has some within 25 km and at a like depth for S1 (2), S3 (3), S6 (3), S3 moved (5) and S9 moved (6), none for the others. The nearest to any of our places is VM03-101, 2.9 km from S3 moved: clay, clay with shells of foraminifera, silty clay and thin layers of silt, one upon the other. Thin layers could make a row of later echoes. But VM03-047, 3 km from S6, has layers of clay, too, and S6 does not stand out.
- **The cruise of the Marion Dufresne in 2002** ([report 2004-1358](https://cmgds.marine.usgs.gov/publications/of2004-1358/) of the U.S. Geological Survey): silty clay with a smell of hydrogen sulphide below 1.5 m and gas from 6.5 m on in core MD02-2570, 6.8 km from S3. Clay with shells, light and rich in lime in the first 3 m, in two cores 18 and 20 km from S9 moved.

**Nothing here tells S3 moved and S9 from the others.** Nobody has taken a sample at the microphones themselves, as far as we found.

## Do we get back what we put in?

We laid echoes of known size and stretch into the real clicks of 40 whales in 20 recordings, 14.6 to 19.2 ms after the click, where the ground of these places cannot answer. Each is made of copies of the click itself: a first return, and twelve faint ones with random phases, .35 to 2 ms behind it. They move as the whale swims. Then the program looked for them as for real ones ([laid_in.py](laid_in.py), [output](laid_in.txt), [each one](laid_in.csv)).

- **The stretch comes back right:** .06 to .07 for 0, .32 to .35 for .30, .62 to .64 for .60, .78 to .80 for .80.
- **What comes back reads 1.6 to 2.0 dB too low,** whatever the size, and 2.6 dB in one of twelve cases. We do not correct for it.
- **Stretched echoes are lost more often:** 101 of 120 sharp ones were followed, 97 with .30, 87 with .60 and 54 with .80. So a place with a long echo keeps its shorter ones. That makes places look more alike, not less.

## The same hours read twice

21 hours of T-2959 were read again from beginning to end with the programs of this test ([hours](known_hours.csv), [whales](read_again.csv)). The SHA-256 of each is the one in our list of [T-2871](../gulf-fast-start/recordings.csv). In 19 there are whales that count in both readings. (The column *full* is empty in the second reading, as these hours were read before the program counted clicks that are cut off.) The middle whale of an hour differs by 1.1 dB (order +.86) and .11 in the stretch (+.71). For the first return alone it is 2.6 dB (+.56): which return is the first is the least sure part. The plan said 1.7 dB and .07. That was another way to pair the whales, and we trust the later one, as its program is public.

## How the hours were chosen, and who had opened them

[The plan](plan.md#the-new-sound) has the rule, [hours.txt](hours.txt) how many hours each step left, [choose_hours.py](choose_hours.py) the program.

**87 of the 217 hours had been opened by ourselves** for the echo remover [T-2975](../../discoveries/distil-echoes.md), which the first version of the plan did not say. We found it while the hours were read and wrote it down at 06:31 UTC, twelve minutes before the count. T-2975 took the length, the distance and the depth of the whales from them, and in 68 the delay of the ground's echo. It did not measure how much comes back, or for how long. [recordings.csv](recordings.csv) marks these hours, and the table above counts without them. Others had opened a few hours for other questions ([plan](plan.md)).

## Slips, and what changed after the plan

| When, 27 December, UTC | What |
| --- | --- |
| 06:03 | Plan and programs public |
| 06:31, before the count | 87 hours had been opened before. The rules and the hours stay. The questions of after.py and the books were public from here on |
| 06:43 | The count |
| 06:53, after it | Two slips of the plan: the box of the recorder was not thought of, and the whale's own second pulse does stand in the way. We start to read 76 more hours |
| 07:12 | These hours hold mostly ships, which the plan had not thought of either |

The programs that measure and count ([two_numbers.py](two_numbers.py), [rules.py](rules.py), [course.py](course.py), [read_hours.py](read_hours.py)) are those of 06:03. Only a command that makes a picture was added. [beside.py](beside.py), [later.py](later.py) and [box_hours.py](box_hours.py) came after the count, and nothing in them has a vote.
