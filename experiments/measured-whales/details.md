# Details: how far away is the whale?

What stands behind the [page](../../theories/current/measured-whales.md) and would make it too long: each of the 19 whales with its reason, the two doubles, the changes step by step, and all checks. The pictures are on the page. 26 December 2026, @Tenischev with Claude Code (Claude Opus 5.6), [#3251](https://github.com/DenisSergeevitch/whales2human/pull/3251). [Plan](plan.md) · [Replay](../README.md#how-far-away-is-the-whale)

## The four rules and the practice day

**How to read the table.** Each row is one question, with the line that we had drawn before the count. In brackets stand 95% ranges, from drawing the pairs of a whale and a microphone again by lot.

| Question | What was asked for | Practice day, one whale | **The test** | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. Is the distance right? | eight pairs or more, wrong by 20 in 100 or less in the middle, upper end 30 or less | 3, 10, 4 and 10 at four microphones | **6** (3 to 18), six pairs | **no verdict, too few** | right wherever we could check it, but we could not check it often enough |
| 2. Does it take both echoes? | eight pairs, nearer to the truth than the guess | nearer at all four | 17 in 100 nearer (32 to 0), the guess is wrong by 23 | no verdict, too few | it looks so |
| 3. Is the depth right? | eight pairs, nearer to the truth than 700 m for every whale | 74 to 209 m too small | wrong by 236 m, the 700 m by 176 m | no verdict, too few | and the judge itself hardly knows the depth, [see below](#every-microphone-says-the-same-depth) |
| 4. Does the echo sort the clicks? | 80 of 100 clicks right, lower end 70 or more | 78, two whales 400 m apart | **68** (49 to 81), twelve pairs, unsorted 34 | **undecided** | two of three clicks go to the right whale, and twelve pairs are too few to rule out four of five |

**Rule 4 corrected after a [review](https://github.com/DenisSergeevitch/whales2human/pull/3251#pullrequestreview-6516154819) by @DenisSergeevitch, 26 December.** We had written "not held", with a range of 54 to 79. For that our program had drawn the 19 pieces by lot one by one. The plan puts the pieces of one whale at one microphone together. That makes 12 pairs and a range of 49 to 81, and 80 lies inside. So the rule is undecided. The plan also asks that every rule holds without any one whale and any one microphone. For rule 4 our program had not looked at that. Without whale 0 only 57 of 100 clicks are right. The ranges of rules 1 to 3 were drawn by pairs from the start ([output](count.txt)).

The two days: 30 March 2002 with one whale at four microphones for the practice, 25 March 2002 with 20 minutes at five microphones on the floor, 1,650 m deep and 4 to 5 km apart, for the test.

## Who did what before

[Laplanche and others 2005](https://doi.org/10.1121/1.2033567) had the distance and depth from one microphone and two echoes in open water. [Nosal and Frazer 2006](https://doi.org/10.1016/j.apacoust.2006.05.005) followed the whale of our practice day by the surface echo at four and more microphones. Here @vezmenov asked whether single echoes at one Bahamas microphone name the whale, and they did not ([T02](../../theories/current/bahamas-echo.md)). @eugeneasib showed that one echo leaves the distance open ([T-2591](../../theories/current/echo-image-constraint.md)). @crimeacs checked the drift of an echo on a tag ([T-2800](../../theories/current/echo-direction.md)). We knew of no check of one microphone on the ground against a measured place with several whales at once.

## Every whale, with a reason

The program heard 19 whales at single microphones. As far as we can tell after the count they are four whales, P, Q, R and S. One whale is heard at several microphones, and sometimes one microphone hears it in two or three pieces. A team at Toulon speaks of four whales in its demonstration of this recording, too, and shows five tracks in its paper (both named in [T02](../../theories/current/bahamas-echo.md)). The judge of the plan is sure of ten. For all 19 we asked after the count: from which way do just these clicks come to the other microphones in time ([after.py](after.py), [output](after.txt))?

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

**In all, 13 of 19 are right within 20 in 100.** Of the ten that count by the plan it is nine, because F 1 is wrong by 21 now. Three of the four mix-ups are among the nine whales of which the judge of the plan is not sure. So it had shown us the better half. The nineteen are 11 of the 20 pairs that four whales and five microphones can make. By the judge of the plan with its seven whales it is 6 of 35.

## Two doubles among the judge's whales

**A mirror image.** The microphones B, C and F stand on one line: C is 57 m beside the line from B to F, which is 7.6 km long. Three microphones on a line cannot tell on which side of it a whale is. The judge's whale 2 lies 169 to 499 m from the mirror image of its whale 0, at all nine moments. And both use the same clicks: at B, C and F 611 of the 754 clicks of whale 2 are clicks of whale 0, too. If we wait for them at a wrong time, it is 16. At A and E, which stand beside the line, it is 18 of 120.

**A lost piece.** Between minute 5 and 10 the tracker loses whale 1 and finds a part of its track as whale 4. All six places of whale 4 lie 49 to 143 m beside the straight way of whale 1 from its place at minute 2 to that at minute 12. What the tracker then still calls whale 1 lies 318 to 588 m beside this way. The reason is in its rules: around a track that it has, it closes 300 m for all others.

The judge's program gives seven whales, two of them for a minute or less. We found both doubles from its places and arrival times alone, without our own program ([doubles.py](doubles.py)). But we looked only because rule 4 had missed its 80. **The plan once more, without the doubles** ([output](doubles.txt)):

| Rule | By the plan | Without the doubles, no verdict |
| --- | --- | --- |
| 1. Distance | 6 (3 to 18) in 100, six pairs | 7 (4 to 21), eight pairs. It would have passed |
| 2. Both echoes against the guess | −17 (−32 to 0) in 100 | −11 (−25 to 2). Undecided |
| 3. Depth against 700 m | +3 (−129 to 120) m | +34 (−79 to 136) m. Undecided |
| 4. Clicks | 68 (49 to 81) of 100, 57 without whale 0. Undecided | 80 (71 to 86), 1,809 of 2,252, but 74 without whale 0. Undecided |

**T-1254 stands.** Its finding, one shared course, rests on whales 0, 1 and 3, and these are three different whales. With the lost piece put right it is a little clearer, +.992 instead of +.986. The doubles are the two shorter tracks, drawn in grey in its picture.

## Every microphone says the same depth

Microphones that all stand on the ground cannot tell the depth well by arrival times. The judge's depths jump between 37 and 1,580 m. So our rule 3 had a poor judge, and we should have seen that before.

The surface echo does it better, as Nosal and Frazer had shown. We used one free number, the mean speed of sound on the way over the surface. With 1,514 m/s two microphones that hear the same whale within 20 s differ by 12 m in the middle of 42 comparisons, and by 8 m in 59 comparisons on the practice day. Two different whales differ by 123 m. The test alone would choose 1,513 m/s, the practice day alone 1,516 ([depth.py](depth.py), [output](depth.txt)).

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
- **Do the whales with many clicks decide rule 4?** With every pair of a whale and a microphone the same, whatever its number of clicks, it is 66 in 100 instead of 68, and with every piece the same 64. With only the ten of which the judge is sure it would be 81, but the plan counts all 19 ([output](after.txt)).
- **Another guess?** The 430 m of #2975 instead of 700 m makes the guess worse, wrong by 32 in 100.
- **Is the truth after the count true?** Clicks of one whale that were sorted at two microphones lead to ways that lie 72 m apart, in the middle of 18 pairs. One pair is 710 m apart: whale P swims a curve at A 0, and we had drawn a straight way. At F 1 two ways fit nearly equally well (76 and 80). We took the one where the other microphones hear whale P, the other one leads 9 km away to a place where nobody hears a whale. With the clicks moved to wrong times the agreement never reached that of the real ones, in 190 tries.

## How it was checked

- **A second program,** written from the words of the plan in plain Python, counts the same: 6 (3 to 18), −17 (−31 to 0), +3 (−129 to 125) and 1,510 of 2,210 clicks ([recount.py](recount.py), [output](recount.txt)).
- **When what was public.** The [plan](https://github.com/Tenischev/whales2human/blob/f3b617fbc/experiments/measured-whales/plan.md) with all programs was online at 04:46:38 UTC on 26 December. The 20 files of the test were fetched from 04:46:47 and first counted at 04:48:53.
- **What we knew.** From T-1254 how many whales its tracker finds, their scores, that they share a course, and the best speed of sound. No place, no depth and no distance.
- **What needs no sound.** All counts run from tables in [this folder](../../experiments/README.md#how-far-away-is-the-whale). The [37 recordings](recordings.csv) are listed with size and SHA-256.

## The size of the head as a name

Do two microphones read the same pulse of the head, within .15 ms? By the plan no whale could be compared with itself, and two whales were alike in 1 of 3 pairs. That one pair is the lost piece, so in truth one whale. With it put right one whale is alike in 3 of 3 pairs, two whales in 0 of 6. For whale P it is 4.69 to 4.73 ms at A, B, E and F, but for the mix-up at A 0. For whale S it is 7.06 to 7.23 ms at B, C and E. For Q and R it is not clear. A lead, too.

**Depth over time.** [Four whales for 20 minutes](depth.csv), about one value each half minute, for anybody who wants to know how they hunt.
