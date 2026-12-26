# NEW · One microphone says how far away a whale is: ten of ten right within 20 in 100, but too few for a verdict (Bahamas, planned test)

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [PR to follow](https://github.com/DenisSergeevitch/whales2human/pulls/Tenischev) · [Plan](../../experiments/measured-whales/plan.md) · [Replay](../../experiments/README.md#how-far-away-is-the-whale)

**A microphone on the sea floor hears each click of a whale three times: straight, off the ground and off the surface. From these echoes our program says how far away the whale is. In the Bahamas five microphones on one clock could check it. Together they know the place by arrival times, without any echo. Every distance that could be checked was right. But there were too few of them. By our own plan there is no verdict.**

- **The distance.** Ten of ten are right within 20 in 100, the middle one within 6, for whales 1.9 to 7.4 km away. But these ten are only six different pairs of a whale and a microphone. We had asked for eight.
- **Whose click is it? This rule failed.** Of the clicks that the program gave to one whale 68 in 100 are clicks of that whale. We had asked for 80. Without any sorting it is 34.
- **Two of the judge's seven whales are doubles.** One is the mirror image of another whale, one is a lost piece of a track. With both put right and nothing else changed, both rules would have passed: eight pairs, wrong by 7 in 100, and 80 in 100 clicks right. We found this after the count. So it is a lead and no verdict.
- **The surface echo tells the depth, and every microphone says the same.** Two microphones differ by 12 m in the middle of 42 comparisons. So now we know where the four whales were, and why the program erred where it did.

![Two panels. Left the program with both echoes: ten filled dots lie on the line or in the grey band, of nine hollow marks four lie in the band. Right the guess with the surface echo alone: four of ten filled dots lie in the band](../../experiments/measured-whales/distances.png)

*How to read it: each dot is one whale as one microphone heard it, none is left out. To the right goes its distance by the arrival times at all five microphones, upwards its distance by this one microphone and its echoes. On the line both say the same, in the grey band they differ by 20 in 100 or less. Filled dots count by our plan. Hollow ones could be judged only after the count. Left the program. Right a simple guess for comparison: the surface echo alone, with every whale 700 m deep.*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. In brackets stand 95% ranges, from drawing the pairs of a whale and a microphone again by lot.

| Question | What was asked for | Practice day, one whale | **The test** | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. Is the distance right? | eight pairs or more, wrong by 20 in 100 or less in the middle, upper end 30 or less | 3, 10, 4 and 10 at four microphones | **6** (3 to 18), six pairs | **no verdict, too few** | right wherever we could check it, but we could not check it often enough |
| 2. Does it take both echoes? | eight pairs, nearer to the truth than the guess | nearer at all four | 17 in 100 nearer (32 to 0), the guess is wrong by 23 | no verdict, too few | it looks so |
| 3. Is the depth right? | eight pairs, nearer to the truth than 700 m for every whale | 74 to 209 m too small | wrong by 236 m, the 700 m by 176 m | no verdict, too few | and the judge itself hardly knows the depth, [see below](#every-microphone-says-the-same-depth) |
| 4. Does the echo sort the clicks? | 80 of 100 clicks right, lower end 70 or more | 78, two whales 400 m apart | **68** (54 to 79), unsorted 34 | **not held** | two of three clicks go to the right whale, not four of five |

## Why ask

[#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) hears a whale through its echoes. Its page says what is missing: "Nobody has measured these whales." Reviews asked for whales of known distance, or for a second microphone on the same clock. @Tenischev set the goal: check the distance of our program against microphones that know the place.

[Laplanche and others 2005](https://doi.org/10.1121/1.2033567) had the distance and depth from one microphone and two echoes in open water. [Nosal and Frazer 2006](https://doi.org/10.1016/j.apacoust.2006.05.005) followed the whale of our practice day by the surface echo at four and more microphones. Here @vezmenov asked whether single echoes at one Bahamas microphone name the whale, and they did not ([T02](bahamas-echo.md)). @eugeneasib showed that one echo leaves the distance open ([T-2591](echo-image-constraint.md)). @crimeacs checked the drift of an echo on a tag ([T-2800](echo-direction.md)). We knew of no check of one microphone on the ground against a measured place with several whales at once.

## How it works

1. **The echo off the surface** comes .1 to .9 s after the click. It tells how much longer the way over the surface is.
2. **The copy off the ground** comes some 1 to 5 thousandths of a second (ms) after the click, because the microphone hangs a few metres above the ground. It tells the angle at which the sound arrives.
3. **Both together are the address,** distance and depth. The formula is that of #2975, unchanged.
4. **Pulses from inside the head** come just as early as the copy off the ground. One microphone can tell them apart: they follow the click and the surface echo alike. The copy at the angle of the straight way follows the click alone.
5. **The judge** is the published tracker of @abarsegov ([T-1254](../../discoveries/shared-course.md)), unchanged. It knows the arrival times at five microphones and no echo.
6. **Two days.** All rules come from 30 March 2002, with one whale at four microphones. The test is 25 March 2002, 20 minutes at five microphones on the floor, 1,650 m deep and 4 to 5 km apart. The plan with all programs was public before we fetched its sound.

## Every whale, with a reason

The program heard 19 whales at single microphones. As far as we can tell after the count they are four whales, P, Q, R and S. One whale is heard at several microphones, and sometimes one microphone hears it in two or three pieces. A team at Toulon speaks of four whales in its demonstration of this recording, too, and shows five tracks in its paper (both named in [T02](bahamas-echo.md)). The judge of the plan is sure of ten. For all 19 we asked after the count: from which way do just these clicks come to the other microphones in time ([after.py](../../experiments/measured-whales/after.py), [output](../../experiments/measured-whales/after.txt))?

*How to read it: "+" is too far, "−" too near, in 100 parts of the true distance. The judge of the plan has no sign, because the rule asks only for the size of the error. "Changed program" is explained [below](#what-would-have-made-it-better).*

| Heard as | Whale | Minutes | The program | Judge of the plan: truth, wrong by | After the count: truth, wrong by | Changed program | Reason |
| --- | --- | --- | ---: | --- | --- | ---: | --- |
| A 0 | P | 0 to 9 | 1,694 m | not sure | 3,320 m, −50 | −4 | **mixed up**, and the program itself was not sure |
| A 1 | Q | 0 to 3 | 1,359 m | not sure | 2,385 m, −43 | 0 | **mixed up** |
| A 2 | R | 1 to 5 | 2,051 m | 2,198 m, 8 | 2,285 m, −10 | −1 | right |
| A 3 | Q | 4 to 9 | 3,685 m | not sure | 2,243 m, +64 | +71 | **mixed up**, and the change does not help. Perhaps pulse and copy fall on one place here |
| A 4 | P | 6 to 18 | 2,927 m | not sure | 3,182 m, −8 | +1 | right |
| A 5 | R | 6 to 11 | 1,821 m | not sure | 1,918 m, −5 | +6 | right |
| A 6 | R | 15 to 19 | 1,732 m | 1,867 m, 7 | 1,933 m, −10 | +4 | mixed up, but it costs little here |
| A 7 | R | 16 to 17 | 1,824 m | 1,886 m, 4 | 1,927 m, −5 | +1 | right |
| B 0 | P | 1 to 3 | 7,634 m | 7,387 m, 4 | 7,386 m, +3 | +3 | right |
| B 1 | S | 3 to 6 | 3,946 m | 3,928 m, 1 | 3,909 m, +1 | +9 | right |
| B 2 | S | 13 to 17 | 3,053 m | 3,467 m, 13 | 3,522 m, −13 | −3 | right |
| C 0 | S | 0 to 12 | 2,484 m | not sure | 3,550 m, −30 | −21 | too near, as if the microphone hung 8 m over the ground |
| E 0 | Q | 2 to 5 | 4,494 m | not sure | 5,011 m, −10 | −3 | right |
| E 1 | S | 3 to 15 | 1,402 m | not sure | 1,529 m, −7 | +5 | right |
| E 2 | P | 12 to 16 | 3,788 m | 4,509 m, 18 | 4,436 m, −15 | −6 | right |
| F 0 | R | 0 to 6 | 4,414 m | 5,476 m, 19 | 5,502 m, −20 | −14 | too near, as if the microphone hung 7 m over the ground |
| F 1 | P | 7 to 14 | 3,939 m | 4,757 m, 18 | 4,947 m, −21 | −14 | too near, as if the microphone hung 7 m over the ground |
| F 2 | R | 15 to 19 | 5,775 m | 5,911 m, 2 | 5,910 m, −2 | −3 | right |
| F 3 | P | 16 to 18 | 4,101 m | not sure | 5,327 m, −23 | −16 | too near, as if the microphone hung 7 m over the ground |

**What went wrong most: a mix-up.** At A 0, A 1 and A 6 the program took the ground's copy for a pulse of the head. It leaves the place of such a pulse out, so it had to take some other mark for the copy. At A 0 this was the pulse of the head itself. At A 3 both seem to fall on one place, so the copy was left out, too. The distance then comes out half as large, or more than half as large again.

**In all, 13 of 19 are right within 20 in 100.** Of the ten that count by the plan it is nine, because F 1 is wrong by 21 now. Three of the four mix-ups are among the nine whales of which the judge of the plan is not sure. So it had shown us the better half. The nineteen are 11 of the 20 pairs that four whales and five microphones can make.

## Two doubles among the judge's whales

**A mirror image.** The microphones B, C and F stand on one line: C is 57 m beside the line from B to F, which is 7.6 km long. Three microphones on a line cannot tell on which side of it a whale is. The judge's whale 2 lies 169 to 499 m from the mirror image of its whale 0, at all nine moments. And both use the same clicks: at B, C and F 611 of the 754 clicks of whale 2 are clicks of whale 0, too. If we wait for them at a wrong time, it is 16. At A and E, which stand beside the line, it is 18 of 120.

**A lost piece.** Between minute 5 and 10 the tracker loses whale 1 and finds a part of its track as whale 4. All six places of whale 4 lie 49 to 143 m beside the straight way of whale 1 from its place at minute 2 to that at minute 12. What the tracker then still calls whale 1 lies 318 to 588 m beside this way. The reason is in its rules: around a track that it has, it closes 300 m for all others.

The judge's program gives seven whales, two of them for a minute or less. We found both doubles from its places and arrival times alone, without our own program ([doubles.py](../../experiments/measured-whales/doubles.py)). But we looked only because rule 4 had failed. **The plan once more, without the doubles** ([output](../../experiments/measured-whales/doubles.txt)):

| Rule | By the plan | Without the doubles, no verdict |
| --- | --- | --- |
| 1. Distance | 6 (3 to 18) in 100, six pairs | 7 (4 to 21), eight pairs. It would have passed |
| 2. Both echoes against the guess | −17 (−32 to 0) in 100 | −11 (−25 to 2). Undecided |
| 3. Depth against 700 m | +3 (−129 to 120) m | +34 (−79 to 136) m. Undecided |
| 4. Clicks | 68 (54 to 79) of 100 | 80 (73 to 85), 1,809 of 2,252. It would have passed |

**T-1254 stands.** Its finding, one shared course, rests on whales 0, 1 and 3, and these are three different whales. With the lost piece put right it is a little clearer, +.992 instead of +.986. The doubles are the two shorter tracks, drawn in grey in its picture.

## Every microphone says the same depth

![Four panels, one for each whale, depth over 20 minutes. The marks of different microphones lie on one curve in each panel. The grey crosses of the judge jump up and down by hundreds of metres](../../experiments/measured-whales/depths.png)

*How to read it: every mark is about a minute of clicks at one microphone. Its depth comes from the delay of the surface echo and from the distance over the ground by arrival times. Marks of one whale at different microphones fall on one curve. The grey crosses are the depths of the judge.*

Microphones that all stand on the ground cannot tell the depth well by arrival times. The judge's depths jump between 37 and 1,580 m. So our rule 3 had a poor judge, and we should have seen that before.

The surface echo does it better, as Nosal and Frazer had shown. We used one free number, the mean speed of sound on the way over the surface. With 1,514 m/s two microphones that hear the same whale within 20 s differ by 12 m in the middle of 42 comparisons, and by 8 m in 59 comparisons on the practice day. Two different whales differ by 123 m. The test alone would choose 1,513 m/s, the practice day alone 1,516 ([depth.py](../../experiments/measured-whales/depth.py), [output](../../experiments/measured-whales/depth.txt)).

## What would have made it better

We looked for the reasons of the errors and found three. **All three were chosen on this test. New sound has to show whether they hold.**

1. **A pulse of the head has to be seen after the surface echo, too.** That was our own idea, but the rule in the plan let a pulse pass that was strong after the click alone. We now ask for a strength of 1.5 there.
2. **Sound is faster on the way over the surface,** because the water there is warm. We take the 1,514 m/s from above, and 1,495 for the straight way as the judge does. The plan had 1,500 for both.
3. **The microphones hang higher than we were told.** The makers of the range write 4 to 5 m, we took 4.5. Here 5.5 m fits best, and also on the practice day at four other microphones. It differs from place to place, from 4 to 8 m. A slope of the ground would look the same.

| The program | The test, 19 whales: wrong by, in the middle | within 20 in 100 | within 10 | depth wrong by | Practice day: wrong by | depth wrong by |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| as planned | 10 in 100 | 13 | 7 | 177 m | 9 in 100 | 87 m |
| with 1 | 10 | 15 | 8 | 137 m | 9 | 87 m |
| with 1 and 2 | 12 | 14 | 6 | 95 m | 9 | 66 m |
| **with 1, 2 and 3** | **4** | **17** | **14** | **30 m** | **5** | **28 m** |

*How to read it: the truth here is that found after the count. The second change alone makes the distance worse and the depth better, because two errors of the plan had cancelled each other in part.*

## How we tried to break it

- **Any number would do?** With the copy of another whale in place of the right one the distance is wrong by 35 in 100. As good as the right one it was in 0 of 1,000 tries.
- **One whale or one microphone carries it?** Without any one of them the pairs are wrong by 6 to 12 in 100.
- **Another height?** For heights from 4 to 6.5 m the error of the pairs lies between 6 and 13 in 100.
- **Another guess?** The 430 m of #2975 instead of 700 m makes the guess worse, wrong by 32 in 100.
- **Is the truth after the count true?** Clicks of one whale that were sorted at two microphones lead to ways that lie 72 m apart, in the middle of 18 pairs. One pair is 710 m apart: whale P swims a curve at A 0, and we had drawn a straight way. At F 1 two ways fit nearly equally well (76 and 80). We took the one where the other microphones hear whale P, the other one leads 9 km away to a place where nobody hears a whale. With the clicks moved to wrong times the agreement never reached that of the real ones, in 190 tries.

## What it does not show

- **That one microphone is right in general.** By our plan this is open. All of it is one encounter of 20 minutes, with four whales.
- **Shallow or rough places.** Here the ground is 1,650 m deep, the water is quiet, and the clicks are loud.
- **Calls.** These are hunting clicks. At a Pacific reef the ground's echo of a call [did not tell who called](https://github.com/Tenischev/whales2human/blob/echo-tells-who/theories/failed/echo-tells-who.md).
- **That the three changes are right.** They were fitted to this test.
- **Exact places.** Nobody has put a tag on these whales. The judge's own places can be off by some tens of metres, and more where a whale turns.

## How it was checked

- **A second program,** written from the words of the plan in plain Python, counts the same: 6 (3 to 18), −17 (−31 to 0), +3 (−129 to 125) and 1,510 of 2,210 clicks ([recount.py](../../experiments/measured-whales/recount.py), [output](../../experiments/measured-whales/recount.txt)).
- **When what was public.** The [plan](https://github.com/Tenischev/whales2human/blob/f3b617fbc/experiments/measured-whales/plan.md) with all programs was online at 04:46:38 UTC on 26 December. The 20 files of the test were fetched from 04:46:47 and first counted at 04:48:53.
- **What we knew.** From T-1254 how many whales its tracker finds, their scores, that they share a course, and the best speed of sound. No place, no depth and no distance.
- **What needs no sound.** All counts run from tables in [this folder](../../experiments/README.md#how-far-away-is-the-whale). The [37 recordings](../../experiments/measured-whales/recordings.csv) are listed with size and SHA-256.

## What it is good for, and what comes next

- **A distance from one microphone.** Many recordings of sperm whales come from one microphone near the sea floor. If the changed program holds on new sound, such a recorder can tell how far away and how deep a whale is.
- **A next test** needs other sound in which the place of the whale is known: several microphones on one clock, or a lander with four channels that knows the angle of every click, as in [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). It should start with the three changes, in a plan that is online first.
- **The size of the head as a name.** Do two microphones read the same pulse of the head, within .15 ms? By the plan no whale could be compared with itself, and two whales were alike in 1 of 3 pairs. That one pair is the lost piece, so in truth one whale. With it put right one whale is alike in 3 of 3 pairs, two whales in 0 of 6. For whale P it is 4.69 to 4.73 ms at A, B, E and F, but for the mix-up at A 0. For whale S it is 7.06 to 7.23 ms at B, C and E. For Q and R it is not clear. A lead, too.
- **Depth over time.** [Four whales for 20 minutes](../../experiments/measured-whales/depth.csv), about one value each half minute, for anybody who wants to know how they hunt.

## Thanks

The sound was given to the Monaco workshop of 2005 by NAVSEA Newport and AUTEC and is kept by NOAA ([SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings)), [described by Adam and others 2006](https://doi.org/10.1016/j.apacoust.2006.05.013). The height of the microphones is from [Ward and others 2008](https://jcaa.caa-aca.ca/index.php/jcaa/article/download/1992/1739/2129). The judge is the work of @abarsegov.
