# T-3821 · At one mooring the sea floor sends back about as much of a whale's click on other days, and about as late (planned test in the Gulf, two of eight places carry it)

27 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#3821](https://github.com/DenisSergeevitch/whales2human/pull/3821) · [Plan](../experiments/two-numbers/plan.md) · [Details](../experiments/two-numbers/details.md) · [Replay](../experiments/README.md#two-numbers-for-the-ground)

**Near the sea floor a microphone hears each click of a sperm whale twice: straight, and off the ground. @Tenischev wanted two numbers for this second sound: how much of the click comes back, and how much longer the ground makes it. We measured both in 217 hours from eight places in the Gulf of Mexico. For both numbers recordings of one place are more alike than recordings of different places, and none of 20,000 lots does as well. But two of the eight places carry this. There about three times as much comes back as elsewhere, and most of it late. The other six cannot be told apart. Two recorders at one place do not agree surely, so this is shown for a mooring, one microphone on its anchor, and not for a place.**

- **Both rules of the plan held.** The plan was public before this sound was opened for the question.
- **The ground makes the click longer everywhere.** In the middle recording two thirds of what comes back come later than a copy of the click would. So whoever takes a plain copy of the click out of the sound, as [our own program](distil-echoes.md) does, leaves most of the echo in.
- **The first return alone does not do.** It is not shown to belong to the place (chance .05). [T-2959](../theories/current/seabed-copy.md) used a number close to it, and it did not tell mud from rock.
- **The two numbers do not name the ground.** World maps say mud at all eight places, and samples from the bottom say it at the seven that have some, also at the two that stand out.

![Eight panels, one for each place. Each has a cloud of blue dots, one a recording. At S3 moved and S9 the dots crowd in the upper right: much comes back, and late. At the other six they lie further left and lower, and wide apart](../experiments/two-numbers/places.png)

*How to read it: each blue dot is one recording, the middle of its whales. To the right more comes back, upwards more of it comes late. The dashed lines cross in the middle of the place. Light blue: the whale's own second pulse may stand in the way. Orange rings: recordings of T-2959, known before. Grey: the other places. The angle is taken out, so a dot can stand above 1. None of the 97 recordings is left out. 26 lie far from their place, [with what we see in each](../experiments/two-numbers/details.md#every-recording-far-from-its-place). S3 and S9 were moved by about 50 km in 2019 and S1 by 74 km, so *S3 moved* is a place of its own.*

**How to read the table.** *What comes back* is the energy of the ground's echo beside that of the click, in the 2.2 ms after its first return. *The stretch* is the share of it that comes later than .15 ms after the first return. A perfect copy of the click has .03. In brackets stands the range of the middle if the recordings are drawn again.

| Place | Recordings, whales | What comes back | The stretch | In plain words |
| --- | ---: | ---: | ---: | --- |
| **S9** | 16, 38 | **-17.7 dB** (-20.6 to -17.0) | **.86** (.79 to .91) | a 60th of the click, nearly all of it late |
| **S3 moved** | 18, 47 | **-18.1 dB** (-19.7 to -17.1) | **.89** (.88 to .92) | the same |
| S1 moved | 14, 28 | -22.4 dB (-27.2 to -20.5) | .54 (.46 to .65) | a 170th, half of it late |
| S1 | 12, 32 | -22.8 dB (-26.7 to -16.4) | .55 (.33 to .77) | the same |
| S9 moved | 22, 77 | -23.0 dB (-23.9 to -21.5) | .68 (.54 to .72) | a 200th, two thirds of it late |
| S6 | 5, 11 | -23.6 dB (-33.1 to -21.8) | .43 (.31 to .71) | few recordings, wide ranges |
| S7 | 4, 8 | -26.4 dB (-29.7 to -18.0) | .67 (.34 to .86) | the same |
| S3 | 6, 8 | -28.5 dB (-36.5 to -21.9) | .80 (.20 to .96) | the same |

**The two rules, public before the count.** The places are dealt out by lot among the recordings, 20,000 times. A yes needs .025. 1. *What comes back* differs between places: chance .00005, **held**. 2. *The stretch* differs between places: chance .00005, **held**.

**Beside them, without a vote:** with the recorder as the unit it is not shown (chance .30 and .037, 11 recorders at 8 places). So by our plan we say *one mooring* and not *one place*. No two recordings of a place are from the same day. The recordings of T-2959 foretell the order of the places for what comes back (+.75, chance .033), not surely for the stretch (+.57, .10).

## How it is measured

1. **The clicks of one whale** are found by their echoes off the sea surface. What two clicks have in common, up to 20 ms after them, is kept. So noise falls away and echoes stay.
2. **The echo off the ground moves** as the whale swims, the whale's own second pulse does not. The program follows the one that moves.
3. **The delay tells the angle.** Only whales at 22 degrees or steeper count, for three minutes or more. *This cut asks the delay that the program follows,* that of the strongest return, 5 ms or later. *The first return* can come up to a third earlier. There the window of the echo begins, and the angle that one curve takes out for all places is read there, too. **After this shift 58 of the 249 whales stand below 22 degrees** ([both delays](../experiments/two-numbers/details.md#the-cut-at-22-degrees)).
4. **All minutes of a whale are laid over each other,** and the energy is read off.

Echoes of known size and stretch, laid into real clicks by hand, come back with the right stretch and about 1.7 dB too low ([details](../experiments/two-numbers/details.md#do-we-get-back-what-we-put-in)).

## Two places carry the yes

The plan leaves out one place at a time, and the yes stays each time. After the count we left out two. **Without S3 moved and S9 nothing is left (chance .46 and .66).** So the numbers tell two places from six, and not eight from one another.

One recording says little about its place. It lies within 11 dB and .50 of the true middle, ten recordings within 2.3 dB and .12. A quarter of all scatter between recordings goes with the place.

## Is it the ground?

**It is not the noise, the loudness, the angle, or the distance and depth of the whale.** With each of them taken out both numbers hold, and with all together (.0021 and .00015). Where the ground cannot answer yet, and where it cannot answer any more, the places do not differ ([all controls](../experiments/two-numbers/details.md#the-count-and-its-controls)).

**The whale's own second pulse got in the way, and our plan had not seen it.** It comes 3 to 5 ms after the click, and in 54 of 249 whales it stands in the window of the echo. Without them both numbers hold as before (.00005 for each), and also with only the 140 whales whose echo comes 6.5 ms after the click or later, where own pulses are rare. S3 moved then sends back three times as much as the others, and S9 twice as much ([both tables](../experiments/two-numbers/details.md#the-whales-own-second-pulse)). The cut at 22 degrees did not keep it out, because it asks the strongest return and not the first. Without the 58 whales whose first return comes before 5 ms both numbers hold as well (.0001 and .00015). But then the yes needs S3 moved (without it .039 and .071).

**Could it be the recorder?** Each is a box with a number. S9 had box RH407, S3 moved had RH405 and later RH407. At S3 moved both boxes give the same, so there it is the place. S9 was heard with one box only. We read 76 more hours of RH405 at a third place, S7, to see whether it always gives much. It does not (.31, at S3 moved .88, chance .0002). But 18 of the 23 lines that we took for whales there keep time like the propeller of a ship. In the test 5 of 249 do, and both numbers hold without them. So this is a hint and no answer ([box by box](../experiments/two-numbers/details.md#the-box-of-the-recorder)).

![Eight panels with the course of the echo in the 2.2 ms after its first return, one line for each recorder. At S1 moved and S9 moved one high narrow peak and little after it. At S3 moved a low, even line for the whole time, the same for two boxes. At S9 a narrow peak and two humps 1.1 and 1.45 ms later](../experiments/two-numbers/course.png)

*How to read it: the energy of the echo in the time after its first return, all of it is 1. Grey: a perfect copy of the click. Blue and orange: two recorders at one place, in two boxes. S3, S6 and S7 rest on three or four recordings, and so does the orange line of S1.*

**The course of the echo goes with the place and not with the box.** Two recorders at one place are alike (.65), any others less (.25, chance .0001). Two places with one box are no more alike than others (.27 and .28). This is our best sign that the ground does it, but we asked it after the count.

In a [follow-up on the same recordings](../theories/current/returning-sites.md) each of six deployments had four possible matches in a neighbouring campaign, all with different boxes. The time profile picked the right site six times. Reversing the search gave five of six. Requiring the first return to come at least 6.5 ms after the click left only three cases, two right. This uses the full profile, beyond the two numbers above.

## What books expect of mud and sand

@Tenischev said that we should already know both numbers for mud and sand. We worked them out from what books say about the grains, for a flat ground without layers ([how](../experiments/two-numbers/details.md#what-books-expect-of-mud-sand-and-gravel)).

![A map of both numbers. A grey band runs from gravel on the right, where nearly all comes back, over sand, where much comes back and short, to mud on the left, where little comes back and long. Six places of the Gulf lie on or beside the end for mud. S3 moved and S9 lie above the band, where no plain ground of the books is](../experiments/two-numbers/books.png)

*How to read it: each blue dot is the middle of a place, the lines its range. Grey: what books expect for sound that comes in at 30 degrees, a band because nobody knows well how much is scattered inside the ground.*

- **Fine sand:** much comes back, and short (-6 dB, .23 to .25). **Mud:** little, and long (-20 to -28 dB, .44 to .81), because most of the sound goes in and a part of it comes back from inside. So sand and mud should be easy to tell. No place here is known as sand, so this is not tested.
- **Six places lie about where books expect mud.** All eight are mud by the world map, and by samples where there are some.
- **S3 moved and S9 send back more than any mud of the books, and later than any sand.** Layers, shells, gas or a slope could do it. We do not know. The nearest core to S3 moved, 2.9 km off, is clay with thin layers of silt, but cores near other places have layers, too ([maps and cores](../experiments/two-numbers/details.md#what-maps-and-samples-say)).

## What it does not show

- **That the two numbers name the ground.** For that it takes places known as sand or rock.
- **That the ground is all of one kind around a microphone.** The echo comes from a spot 5 to 25 m away on the side of the whale. That may be why recordings of one place differ so much.
- **That whales are heard better with it.** That is the next step.
- **How many animals there were.** The 249 whales are lines of clicks as the program joins them. One animal can make two, and 20 of the 249 could be such a second line. With each counted once both numbers hold as before. The unit of every count is the recording.

## How it was checked

The plan with all programs was public at 06:03:25 UTC on 27 December ([version](https://github.com/Tenischev/whales2human/blob/24354415b2/experiments/two-numbers/plan.md)). The count was made at 06:43:42 UTC ([version](https://github.com/Tenischev/whales2human/tree/d0a09f5f1c/experiments/two-numbers)). All 217 files were read, each with the checksum of the archive ([SHA-256](../experiments/two-numbers/recordings.csv)). **87 of them we had opened before,** for the length of whales in [T-2975](distil-echoes.md). The first version of the plan missed that. A note before the count says it, and without them both numbers hold (.0030 and .0002). All counts can be made again without sound. What came after the count is named as such. No person has checked the programs.

## Who did this before, and what comes next

Ship's sonars have long told grounds apart by two numbers of an echo ([Hamilton 2001](https://www.dst.defence.gov.au/sites/default/files/publications/documents/DSTO-TN-0401.pdf)). What mud and sand send back we took from [Sternlicht and de Moustier 2003](https://doi.org/10.1121/1.1608018). We found nobody who took such numbers from the clicks of whales. In this project the lines of echoes go back to @crimeacs ([T-2800](../theories/current/echo-direction.md)), and @abarsegov's table of click trains ([T-2666](pace-hours-apart.md)) chose the hours. Two slips that @GusevV1987 found in our programs of T-2959 are mended here.

- **Whoever takes echoes out at these recorders** should expect the ground's echo to last 1 to 2 ms, most of all at S3 moved and S9.
- **Done since, with a new plan:** islands of the Pacific, with a ship's sonar as the judge ([T-3987](../theories/current/rocky-islands.md), undecided). There, too, a hydrophone keeps both numbers where it lies, but two hydrophones at one place differ nearly as much as two at different places. **Still open to anybody:** put the stretched echo of the place into our [echo remover](distil-echoes.md) instead of a copy, and see whether the length of a whale is read better. The progress bar stays as it is.
- **Sound:** BOEM, Cornell University and WHOI, [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)). **Ground and papers:** [SSEAFLOOR](../SOURCES.md#sseafloor-known-sea-floor-at-the-recorders) and [SGROUNDECHO](../SOURCES.md#sgroundecho-papers-on-the-echo-of-the-sea-floor).
