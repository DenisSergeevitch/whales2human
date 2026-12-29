# T-3251 · One microphone says how far away a whale is: ten of ten right within 20 in 100, but too few for a verdict (Bahamas, planned test)

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#3251](https://github.com/DenisSergeevitch/whales2human/pull/3251) · [Plan](../../experiments/measured-whales/plan.md) · [Details](../../experiments/measured-whales/details.md) · [Replay](../../experiments/README.md#how-far-away-is-the-whale)

**A microphone on the sea floor hears each click of a whale three times: straight, off the ground and off the surface. From these echoes our program says how far away the whale is. In the Bahamas five microphones on one clock could check it. Together they know the place by arrival times, without any echo. Every distance that could be checked was right. But there were too few of them. By our own plan there is no verdict.**

- **The distance.** Ten of ten are right within 20 in 100, the middle one within 6, for whales 1.9 to 7.4 km away. But these ten are only six different pairs of a whale and a microphone. We had asked for eight.
- **Whose click is it? Undecided, too.** Of the clicks that the program gave to one whale 68 in 100 are clicks of that whale (49 to 81). We had asked for 80. Without any sorting it is 34.
- **Two of the judge's seven whales are doubles.** With both put right and nothing else changed, the rule on distance would have passed. Sorting would have come to 80 in 100, but not without every single whale. We found this after the count. So it is a lead and no verdict.
- **The surface echo tells the depth, and every microphone says the same,** within 12 m in the middle.

![Two panels. Left the program with both echoes: ten filled dots lie on the line or in the grey band, of nine hollow marks four lie in the band. Right the guess with the surface echo alone: four of ten filled dots lie in the band](../../experiments/measured-whales/distances.png)

*How to read it: each dot is one whale as one microphone heard it, none is left out. To the right goes its distance by the arrival times at all five microphones, upwards its distance by this one microphone and its echoes. On the line both say the same, in the grey band they differ by 20 in 100 or less. Filled dots count by our plan. Hollow ones could be judged only after the count. Left the program. Right a simple guess for comparison: the surface echo alone, with every whale 700 m deep.*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. In brackets stand 95% ranges, from drawing the pairs of a whale and a microphone again by lot.

| Question | What was asked for | The test | Held? | In plain words |
| --- | --- | --- | --- | --- |
| 1. Is the distance right? | eight pairs or more, wrong by 20 in 100 or less in the middle, upper end 30 or less | **6** (3 to 18), six pairs | **no verdict, too few** | right wherever we could check it, but we could not check it often enough |
| 2. Does it take both echoes? | eight pairs, nearer to the truth than the guess | 17 in 100 nearer (32 to 0), the guess is wrong by 23 | no verdict, too few | it looks so |
| 3. Is the depth right? | eight pairs, nearer to the truth than 700 m for every whale | wrong by 236 m, the 700 m by 176 m | no verdict, too few | and the judge itself hardly knows the depth |
| 4. Does the echo sort the clicks? | 80 of 100 clicks right, lower end 70 or more | **68** (49 to 81), twelve pairs, unsorted 34 | **undecided** | two of three clicks go to the right whale, and twelve pairs are too few to rule out four of five |

**Rule 4 corrected after a [review](https://github.com/DenisSergeevitch/whales2human/pull/3251#pullrequestreview-6516154819) by @DenisSergeevitch, 26 December.** We had written "not held", with a range of 54 to 79. For that our program had drawn the 19 pieces by lot one by one. The plan puts the pieces of one whale at one microphone together. That makes 12 pairs and a range of 49 to 81, and 80 lies inside. So the rule is undecided. The plan also asks that every rule holds without any one whale and any one microphone. For rule 4 our program had not looked at that. Without whale 0 only 57 of 100 clicks are right.

## Why ask

[#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) hears a whale through its echoes, and its page says what is missing: "Nobody has measured these whales." @Tenischev set the goal: check the distance of our program against microphones that know the place. We knew of no such check of one microphone on the ground with several whales at once ([who did what before](../../experiments/measured-whales/details.md#who-did-what-before)).

## How it works

1. **The echo off the surface** comes .1 to .9 s after the click. It tells how much longer the way over the surface is.
2. **The copy off the ground** comes some 1 to 5 thousandths of a second (ms) after the click, because the microphone hangs a few metres above the ground. It tells the angle at which the sound arrives.
3. **Both together are the address,** distance and depth. The formula is that of #2975, unchanged.
4. **Pulses from inside the head** come just as early as the copy off the ground. One microphone can tell them apart: they follow the click and the surface echo alike.
5. **The judge** is the published tracker of @abarsegov ([T-1254](../../discoveries/shared-course.md)), unchanged. It knows the arrival times at five microphones and no echo.
6. **Two days.** All rules come from 30 March 2002, with one whale. The test is 25 March 2002, 20 minutes, with several whales.

## Every whale

The program heard 19 whales at single microphones. As far as we can tell after the count they are four whales. The judge of the plan is sure of ten of the 19. For all 19 we asked after the count from which way just these clicks come to the other microphones in time. **13 of 19 are right within 20 in 100,** and of the ten that count by the plan nine, the tenth is off by 21. Three of the other six are mix-ups of the ground's copy with a pulse of the head, and three are too near, as if the microphone hung higher than we were told ([each one with its reason](../../experiments/measured-whales/details.md#every-whale-with-a-reason)).

These three mix-ups are all among the nine whales of which the judge is not sure. So it had shown us the better half.

## Two doubles among the judge's whales

**A mirror image.** The microphones B, C and F stand on one line, and three microphones on a line cannot tell on which side of it a whale is. The judge's whale 2 is the mirror image of its whale 0: 611 of its 754 clicks at B, C and F are clicks of whale 0, too. **A lost piece.** Its whale 4 is a part of the track of whale 1. We found both from the judge's own places and times ([doubles.py](../../experiments/measured-whales/doubles.py)), but we looked only because rule 4 had missed its 80.

Without the doubles rule 1 comes to 7 in 100 (4 to 21) on eight pairs and would have passed. Rule 4 comes to 80 of 100 clicks (71 to 86), but to 74 without whale 0, so it would have stayed undecided ([all four rules](../../experiments/measured-whales/details.md#two-doubles-among-the-judges-whales)). **T-1254 stands.** Its finding, one shared course, rests on whales 0, 1 and 3, and these are three different whales.

## Every microphone says the same depth

![Four panels, one for each whale, depth over 20 minutes. The marks of different microphones lie on one curve in each panel. The grey crosses of the judge jump up and down by hundreds of metres](../../experiments/measured-whales/depths.png)

*How to read it: every mark is about a minute of clicks at one microphone. Its depth comes from the delay of the surface echo and from the distance over the ground by arrival times. Marks of one whale at different microphones fall on one curve. The grey crosses are the depths of the judge.*

Microphones that all stand on the ground cannot tell the depth well by arrival times. The judge's depths jump between 37 and 1,580 m. So our rule 3 had a poor judge, and we should have seen that before. The surface echo does it better, as Nosal and Frazer had shown in 2006. We used one free number, the mean speed of sound on the way over the surface, 1,514 m/s ([depth.py](../../experiments/measured-whales/depth.py), [output](../../experiments/measured-whales/depth.txt)).

## What would have made it better

**Three changes, all chosen on this test. New sound has to show whether they hold.** A pulse of the head has to be seen after the surface echo, too. Sound is faster on the way over the surface, because the water there is warm. And the microphones hang 5.5 m above the ground here, and not 4.5 m as we took them to. With all three 17 of the 19 are right within 20 in 100, the middle one within 4, and the depth is wrong by 30 m instead of 177. On the practice day the error falls from 9 to 5 in 100 ([step by step](../../experiments/measured-whales/details.md#what-would-have-made-it-better)).

## What it does not show

- **That one microphone is right in general.** By our plan this is open. All of it is one encounter of 20 minutes, with four whales, in deep and quiet water.
- **That the three changes are right.** They were fitted to this test.
- **Calls.** These are hunting clicks. In calls at a Pacific reef our test [did not show](https://github.com/DenisSergeevitch/whales2human/pull/3247) that the ground's echo tells who called.
- **Exact places.** Nobody has put a tag on these whales. The judge's own places can be off by some tens of metres, and more where a whale turns.

## How it was checked

With the copy of another whale in place of the right one the distance is wrong by 35 in 100, and in 0 of 1,000 tries as good as the right one. Without any one whale or microphone it is wrong by 6 to 12. A second program, written from the words of the plan, counts the same. The [plan](https://github.com/Tenischev/whales2human/blob/f3b617fbc/experiments/measured-whales/plan.md) with all programs was public at 04:46:38 UTC on 26 December, before we fetched the sound of the test. All counts run without sound, the [37 recordings](../../experiments/measured-whales/recordings.csv) are listed with SHA-256 ([all checks](../../experiments/measured-whales/details.md#how-we-tried-to-break-it)).

## What comes next

- **A next test** needs other sound in which the place of the whale is known, and should start with the three changes, in a plan that is online first. If it holds, a single recorder near the sea floor can tell how far away and how deep a whale is.
- **A lead:** two microphones read the same pulse of the head for the same whale, 4.69 to 4.73 ms at four of them for one whale and 7.06 to 7.23 ms at three for another ([details](../../experiments/measured-whales/details.md#the-size-of-the-head-as-a-name)).

The sound was given to the Monaco workshop of 2005 by NAVSEA Newport and AUTEC and is kept by NOAA ([SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings)), [described by Adam and others 2006](https://doi.org/10.1016/j.apacoust.2006.05.013). The height of the microphones is from [Ward and others 2008](https://jcaa.caa-aca.ca/index.php/jcaa/article/download/1992/1739/2129). The judge is the work of @abarsegov.

## Can distance exclude another track?

@alitsvin · [#3669](https://github.com/DenisSergeevitch/whales2human/pull/3669) · The [follow-up](../../experiments/id-rangeselect.md) compared all tracks at each receiver. Five of ten qualifying sequences had a unique match within 20%. Hiding the reference left three unique substitutes. A track may be a duplicate, and only six microphone/track pairs qualified.

A [four-receiver reconstruction](../../experiments/id-rangeout.md) omitted the query microphone from track fitting. Only two of eleven unique assignments could then be checked. Both matched. Timing checks still reuse arrivals from the fitting array.
