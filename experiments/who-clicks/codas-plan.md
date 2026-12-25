# Which of two whales made this coda? The pulses inside its clicks, checked by direction, off Hawaii

**Written 24 December 2026, before the spacing of the pulses was measured in any of the seven test encounters.** The rule was settled on one day, 19 July 2017, which is not part of the test. **Scored once, on 24 December at 18:25 UTC: [it holds](#after-the-score), but the last caller is as good a guess.** This is the second test of [T-2686](https://github.com/DenisSergeevitch/whales2human/pull/2686), the one its page calls "Codas off Hawaii". It does not touch the first, in [Norway](plan.md).

**Question.** The clicks of a sperm whale consist of pulses at a steady spacing, longer in longer whales. Two whales call from two directions. A coda follows from one of the two directions. Is its spacing nearer to that of the whale in the same direction than to that of the other whale? The array gives the direction from arrival times. The spacing comes from inside each click. Neither is used to find the other.

**Why.** Almost every question about an exchange of codas needs to know who called. Off Hawaii we have direction. If the spacing agrees with it, it is a second and independent sign of the caller within the same minute. Whether it still names the whale later is not tested here.

**Expected.** The spacing is right in 75 to 80% of the cases. Loudness, tempo and "the whale that called last goes on" are worse. The spectrum of the click may do as well as the spacing.

## What exists

- Closest: the first test of T-2686, the same check for hunting clicks of males in Norway. Here it is codas in the open sea.
- [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475) measured one spacing per coda on 19 July and used it together with direction to tell whales apart. It did not ask whether the two agree. [T-1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) has a median spacing per group for that day.
- In the test encounters we found one published number: a median of 3.91 ms over five click trains of 31 July, in [T-1564](../../theories/current/blind-audio-w01.md). It names no caller. Others have used the directions, times, loudness and spectra there.
- **What would tell the explanations apart.** If the spacing belongs to the whale, a coda takes after the earlier run from its own direction. That should hold when the other whale called last, and when loudness points the other way. If it belongs to the array or to noise, it is right in half. If it is an echo, it has no third pulse.

## The recordings

NOAA's towed array of 2017 ([S08](../../SOURCES.md#s08-hawaiian-array)), through [T-1539's table of codas](../hawaii-codas-card.md), version 1.3. The unit is the `field_encounter` of that table.

| Encounter | Date | Codas that may give a case | Minutes of sound |
| --- | --- | ---: | ---: |
| 1706-58, **only for settling the rule** | 19 July | 208 | 63 |
| 1706-41 | 16 July | 18 | 23 |
| 1706-77 | 22 July | 13 | 5 |
| 1706-121 | 31 July | 12 | 8 |
| 1706-168 | 19 August | 1 | 2 |
| 1705-97 | 4 September | 14 | 16 |
| 1706-285 | 18 September | 57 | 40 |
| 1705-264 | 28 October | 27 | 21 |
| **Test, seven encounters** | | **142** | **115** |

These counts come from times and directions alone (rule 3). On 19 July 122 of 208 passed rules 7 and 8. On the times and directions of the test that share gives about 54 cases (44 to 66).

Four of the test encounters (16 and 31 July, 18 September, 28 October) helped T-1539 to build and check its table. Nobody chose anything there by spacing. Of these four we had already cut the clicks of the codas out of the sound and read how far they stand out from the noise. No spacing was read from these cuts. The test cuts all seven again, in an empty folder.

## The rule

1. **Runs.** Take every row of `hawaii-codas.csv` without the flags `endfire` and `double`. A row is a run of four clicks or more from one direction. It is a **coda** if `likely` is 0.5 or more. Otherwise it may be a coda or a piece of a steady train.
2. **Direction** is `delay_ms`, the arrival at the far hydrophone minus the arrival at the near one.
3. **The three runs.** For each coda take two earlier runs with the same `encounter` that ended before it began.
   - *Own*: began at most 60 s before the coda, delay within 0.3 ms of the coda's.
   - *Other*: began at most 120 s before the coda, delay 1 ms or more from the coda's.
   - Differences between delays are rounded to 0.001 ms. A coda with at least one run of each kind may give a case. If several qualify, the one that began last among those with a clear spacing (rule 7) counts.
4. **Sound.**
   - Click times are `start` plus the running sum of `gaps_ms`. The place in the file is this time minus `start` in `hawaii-codas-minutes.csv`, for the minute in which the run begins. Clicks after the end of that minute are left out.
   - Hydrophones 0 to 2 are the front array, 3 to 5 the rear one. The first of `pair` hears the click at the click time, the one in `far` hears it `delay_ms` later. From these two on, each next higher number in the same array hears it `delay_ms / ratio` later and each next lower number as much earlier.
   - Take 20 ms from each of the six, from 4 ms before the expected arrival, brought from 500,000 to 100,000 samples per second (`resample_poly` of scipy). A click counts if all six have sound, a run if three clicks count.
5. **Lining up.** Keep 2 to 20 kHz (the rest set to 0 in the Fourier transform of the 20 ms). Find the 0.3 ms with the most energy whose middle lies within 0.8 ms of the expected arrival. Take the unfiltered sound from 1 ms before to 11 ms after that middle, minus its mean. Fade in over 0.6 ms and out over 1.5 ms (raised cosine).
6. **Spacing.**
   - Correlate each cut with itself: Fourier transform over 4,096 points, power kept from 3 to 15 kHz, back, divided by the value at zero. Average over all clicks and hydrophones of the run. This is the **curve**, one value per 0.01 ms.
   - Set negative values to 0 and smooth with a Gaussian of 0.05 ms standard deviation. Read from 1.6 to 7.48 ms in steps of 0.02 ms and divide by the running median over 151 steps, mirrored at the ends.
   - The highest value from 2 to 6.5 ms gives the spacing: the mean lag within 8 steps to each side, weighted by these divided values. **Quality** is that height over the highest value from 2 to 6.5 ms that is more than 15 steps away. Both are rounded to 0.001.
7. **Clear.** Quality is 1.2 or more, and the front three hydrophones alone and the rear three alone give spacings at most 0.1 ms apart.
8. **Cases.** A case is a coda with a clear spacing, a clear *own* run and a clear *other* run whose spacings differ by 0.1 ms or more.
9. **Score.** Right if the coda's spacing is nearer to *own* than to *other*. Ties are left out.
10. **Rivals**, on the same cases, each right if the coda is nearer to *own*:
    - loudness (`level_db`); tempo (mean of `gaps_ms`); time (right if *own* began later than *other*);
    - spectrum of the click: the cut of rule 5 from 0.8 ms before to 1.5 ms after the middle under a Hann window, before any second pulse. Power over 1,024 points divided by its sum, averaged over clicks and hydrophones, in 18 bands of 1 kHz from 2 to 20 kHz, in dB minus their mean. The distance is the root of the summed squared differences.
11. **Upright.** Within 0.17 ms of the spacing the curve reaches higher above zero than below. An echo from a calm surface is upside down.
12. **Third pulse.** A whale's click has a third pulse at twice the spacing. An echo has nothing there. Take the envelope of the curve (size of the analytic signal, 0 to 12 ms, 2 ms of zeros added), divided by its running median over 1.51 ms, and at each lag the highest value within 0.08 ms. A run scores the share of the lags from 4 to 9.5 ms at which this is lower than at twice its spacing. Lags within 0.3 ms of the spacing and of its double are left out. A run with a spacing of 4.75 ms or more has no score.

## What decides

**It holds** if all of these are true:

- 30 cases or more, and four encounters or more with three cases or more each;
- the lower 95% limit of the share right is above 50% (2.5th percentile of 10,000 draws of whole encounters, with replacement);
- chance gives as much in at most 1 of 100 tries (*own* and *other* swapped together within blocks of five minutes from 00:00 UTC, by the start of the coda, 20,000 draws);
- at least 70% of the clear runs score above 0.5 for the third pulse;
- the spacing is right in more than half of the cases in each of four groups. In the first, loudness points to the other whale. In the second, the other whale called last. In the third, all three runs are upright. In the fourth, all three score 0.9 or more for the third pulse.

**It fails** if it does not hold, the first point is met, and the upper limit is below 65%. **Anything else is undecided**, and we say so.

The first three points in made tests on the real times and directions: a useless spacing passes in 1 of 100 and is called a failure in 45. One that is right in 70, 75 or 80% of the cases passes in 48, 72 and 85 of 100.

**Better than a rival** is a separate claim. We make it only where the 95% limits of the difference lie above 0. For the spectrum we do not expect it.

**Also reported, whatever they show:** every encounter and all rivals. Own runs up to 15 s old and older ones. Codas near one of the two spacings and near neither. The result without the largest encounter, without the commonest spacing, and with each pair of spacings counted once in five minutes. The coda read at the rear array against earlier runs read at the front one. How often two runs have like spacings, from one direction and from two.

## What 19 July showed

All of this was seen before the rule was final, so it proves nothing by itself. The numbers are in [codas-july19.txt](codas-july19.txt), the readings in [codas-voices.csv](codas-voices.csv).

| 19 July, 122 cases in 15 blocks of five minutes | Right |
| --- | --- |
| **Spacing** | **100 of 122, 82%** |
| Loudness | 72 of 120, 60% |
| Tempo | 70 of 122, 57% |
| The whale that called last | 68 of 122, 56% |
| Spectrum of the click | 97 of 122, 80% |
| Spacing, where loudness points to the other whale | 38 of 48 |
| Spacing, where the other whale called last | 40 of 54 |

- **Like spacing means like direction.** Of runs up to 10 s apart, 75% of 242 pairs from one direction have spacings within 0.1 ms, and 13% of 356 pairs from two. Five to fifteen minutes later it is 26% of 61 and 22% of 14,276. So the angle alone does not make the spacing.
- **It fades within the minute.** With an own run up to 15 s old 90 of 105 are right, with an older one 10 of 17.
- **One spacing can be followed.** 32 clear runs of that day, 24 of them codas, read 4.51 to 4.63 ms. They spread over 78 minutes, while the ship changed course and their delay ran from +13 to −22 ms.
- **What we tried.** First two methods in three bands and at three quality limits: 67 to 92% right. Then twelve ways to read the correlation at three quality limits: 76 to 97%, and 76 to 86% where 60 cases or more were left. We took round values from the middle. Changing one limit at a time now gives 81 to 85%.

**Two other agents attacked a draft of this plan.** One tried to break it, one counted 19 July again from the words alone. Three things changed before this version:

- The program did not always take the last run of rule 3. Now it does.
- Upright (rule 11) was part of "clear", with a window of 0.08 ms. That let one in five upside-down echoes through. It also threw out real voices: of the 76 clear runs that are not upright, 61 of 74 show a third pulse. It is now a group of its own, with 0.17 ms.
- Nothing stood against an echo with one delay at all six hydrophones. Rule 12 does.

A [second program](codas_recount.py), begun by the second agent from the words, gives the same spacing for all 536 runs and the same 122 cases.

## Could an echo do it?

We remade 19 July from its own clicks. Of each click only the strongest pulse was kept, on noise of the same colour, and one made echo was added at 0.7 of its height ([codas_echo.py](codas_echo.py), [output](codas-echo.txt)). The delay of the echo follows from the direction, so two runs from one direction share it.

| 19 July | Clear runs of 536 | Cases | Right | Third pulse |
| --- | ---: | ---: | ---: | ---: |
| **as recorded** | 345 | 122 | 100 | **92%** |
| one pulse, no echo | 15 | 0 | | |
| echo from the surface above the array, upside down / any phase | 29 / 17 | 3 / 1 | 2 / 1 | 50 / 83% (of 16 and 6 runs) |
| echo with one delay at all six, upside down / any phase / upright | 205 / 134 / 352 | 59 / 36 / 124 | 59 / 35 / 122 | 52 / 54 / 47% |

- **An echo above the array cannot do it.** The two arrays hang at different depths. NOAA's depth tables say that an echo of 4 ms would come 0.38 to 1.61 ms later at the deeper one (middle run of each test encounter), and at most 0.1 ms later in 6 of 411 runs. Rule 7 asks both arrays for the same spacing.
- **An echo made near the whale could.** It has one delay at all six and would look like a perfect voice. It has no third pulse, and that is why rule 12 decides.

## Weak points

- **Direction is not a whale.** Two whales can share an angle, and an array in a line cannot tell left from right. Whales nearer than on 19 July (17 km and more) drift by 0.3 ms within a minute or so. Both lower the score and cannot raise it.
  *Corrected 24 December 2026 (UTC), after the score:* a drift can raise it too, see [the path](#after-the-score).
- **Whales of one size look alike.** Two earlier runs with spacings less than 0.1 ms apart give no case.
- **Six encounters carry the test**, and 18 September has two cases in five. With six, whole encounters alone cannot give less than 1 in 64. The limit of 1 in 100 rests on taking blocks of five minutes as independent.
- The earlier runs may be pieces of steady click trains. The coda itself passed T-1539's score, which looks up to 3 s ahead. Up to 3 of 10 such rows are not codas where many whales click.

## Run it

`E` is the folder `experiments`, `W` an empty folder outside the repository. Python 3.11 or newer, numpy, scipy, soundfile and curl. About 21 GB pass through for the test, 0.1 GB stays. One encounter alone, 1706-77, is five minutes and 1 GB.

```sh
P="python3 -I $E/who-clicks/codas.py $E $W"
$P selftest                       # made clicks
$P count test                     # codas that may give a case, by encounter (codas-before.txt holds this and the next two)
$P depth test                     # the two arrays' depths
$P power test                     # made tests on the real times and directions
$P fetch test --procs 12
$P measure test --procs 12        # writes codas-voices.csv and scores, once
python3 -I $E/who-clicks/codas_recount.py $E $W/cuts 1706-41 1706-77 1706-121 1706-168 1705-97 1706-285 1705-264
```

## After the score

**Added 24 December 2026.** Everything above is as it was [published at 18:20:42 UTC](https://github.com/gulldan/whales2human/commit/ce50536b0), apart from the first paragraph, which got the pointer to this section and the name of the section on the page, and the dated correction under "Weak points". After that the sound of the seven encounters was fetched again: the first cut was made at 18:21:34, the last at 18:25:44, the score at 18:25:45. The program that scored was not changed. The [output](codas-result.txt) and the [second program's](codas-recount.txt) give the same counts.

| What decides | Asked | Came out |
| --- | --- | --- |
| Cases, encounters with three or more | 30, 4 | 46, 6 |
| Right, lower 95% limit | above 50% | **41 of 46**, 83.3 to 95.6% |
| Chance | at most .01 | 0 of 20,000 draws |
| Clear runs above 0.5 for the third pulse | 70% | 93% of 211 |
| Loudness points to the other whale | more than half | 17 of 20 |
| The other whale called last (readable calls, rule 10) | more than half | 5 of 5 |
| All three upright | more than half | 28 of 29 |
| All three with the third pulse | more than half | 22 of 23 |

- **What we expected and did not get.** Time is right in 41 of 46 as well. The difference is 0, with limits of −11 to +7 points. So the spacing is not shown to be better than it. It is better than loudness (+27 to +42) and tempo (+7 to +59). Against the spectrum it is −2 to +32, not shown, as we said beforehand.
- **Fewer cases than the middle of our guess,** 46 for 54, because 53% of the runs were clear and not 64%.
- **The seven are all there are.** Of the 29 encounters in the table only these and 19 July have codas that may give a case.

**What four other agents found.** One read every line against the outputs, one ran everything again from an empty folder, one tried to break it. A fourth counted the points on the 15 cases, the path, time and the directions again from the words below and the tables, without our program. Its counts are the same. Where it had to guess, the words were made exact, and it found that we had named a wrong speed of the path. All of this was counted after the score and has no vote ([codas_after.py](codas_after.py), [output](codas-after.txt)).

- **In 15 cases the direction does not show that *other* is another whale.** Five rest on an echo and ten on the path of the coda's own direction, see the next two points. In these 15 the spacing is right in 12 and time in 15. In the other 31 the spacing is right in 29 (limits 83 to 100%, chance .0002). Time is right in 26, the last caller with every call in 23, the spectrum in 24, loudness in 19, tempo in 15. The 31 meet every condition above, with five encounters of three cases or more. The spacing is ahead of time by +3 to +18 points there and of the last caller with every call by +7 to +41. **We do not claim that.** It was counted after the score, on five encounters, and the spacing and time differ in only seven of the 31, five for the spacing.
- **The path.** The ship passes, so the direction of one place moves. Take the runs of rule 1 that begin within 90 s before or after the coda and lie within 1.5 ms of it, the coda itself included and the other run left out. The speed is the middle one of the slopes between any two of them that begin 5 s or more apart (of an even number the mean of the two in the middle). Follow the coda's direction with it to the start of the other run. If it comes within .75 ms of the other run, that run lies on the path.
  These are ten cases, the codas in rows 201, 1244, 1273, 1274, 1275, 1279, 1286, 1306, 2311 and 2317. In all but 2311 it comes within .5 ms. The speed there is .6 to 1.7 ms a minute. With the movement turned round it is 1 of 46. On 19 July it is 2 of 122, turned round none. Of the cases with the other run within 2.2 ms of the coda it is 10 of 31 here and 2 of 23 there. Fewer than three runs give no speed, and we count such a case as not on the path (codas 97 and 2617, on 19 July 885).
  With runs up to the coda only, 8 lie on the path and 4 with the movement turned round (19 July 4 and none). Without these 8 and the echo the spacing is right in 31 of 33 and time in 28.
  So an earlier call of the same whale, or of a neighbour in line, can pass for the other whale. That can raise the score as well as lower it. Under "Weak points" we wrote that a drift "cannot raise it". That was wrong.
- **Time cannot always be wrong.** *Own* began at most 60 s before the coda, *other* at most 120 s. In 20 cases *other* began more than 60 s before, so time is right by the rule itself. There the spacing is right in 17. In the other 26 time is right in 21 and the spacing in 24.
- **Rule 10 compares readable calls only.** "Time" is right if the last *clear* own run began later than the last *clear* other run. If every call counts, readable or not, the last caller is right in 38 of the 46 (the spacing −5 to +17 points better), and in 112 of all 142 codas that may give a case.
- **Older own calls.** If *own* is the last clear run that began before *other*, then *other* is always the later of the two. The spacing is then right in 10 of 10 (three encounters, five blocks, p = .03), and in 64 of 86 on 19 July (p = .09). If every call counts, readable or not, the last caller is right in 5 of the 10 and in 24 of the 86.
- **The limits are too narrow.** Drawn from only six encounters, they are tighter than 46 independent codas would give. Those would give 76 to 96% for the spacing. Against loudness it would be +17 to +50 points, against tempo +13 to +43, against time −13 to +13. With whole encounters swapped, chance gives as much in 1 of 64.
- **Chance is about half:** 48% with the spacing of a coda from another encounter, 49% with that of a run of the same encounter five minutes away or more.
- **The echo.** Five cases of 31 July share one *other*, row 1006 of the table. It has the rhythm of row 1004 (310, 244 and 232 ms, with one click more inside the second gap) and comes from where row 1005 came, which the table marks as a second arrival of row 1004. In the sound the same five clicks come .334 s earlier from a delay of −21.7 ms, the side of the own whale. Rules 11 and 12 cannot see this, because the echo of a whole call keeps all its pulses. Without row 1006 the spacing is right in 37 of 41, time in 36 of 41, loudness in 22 of 40 and tempo in 24 of 41, and the rule holds.
- **Not one whale a pulse off.** @mussolene [warned](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038061055) that receivers can catch different pulses of one click. Then the delays of the coda and of *other* would differ by a whole number of pulse spacings. Within .2 ms of one to four spacings of any of the three calls they do in 3 of 46 cases. With the distances shuffled among the cases it is 3.4 in the mean of 2,000 times. In the other 43 the spacing is right in 38.
- **Close directions.** The middle distance from the coda to *other* is 1.7 ms here and 6.5 ms on 19 July. In the 21 cases with 2 ms or more the spacing is right in 20 and time in 17.
- **Not the noise.** Read .05 or .09 s before or after each click ([codas_between.py](codas_between.py), [output](codas-between.txt)), 14 to 25 of some 405 runs are clear and no case comes out. In these 35 of 53 stand above .5 for the third pulse, so the 70% of rule 12 was a low bar.
- **Other ways to read the spacing** ([codas_other.py](codas_other.py), [output](codas-other.txt)). The band of rule 6 begins sharply at 3 kHz. That leaves a ripple in the curve and pulls the readings to steps of a third of a millisecond. 71% of the clear ones lie within a quarter of a step of its peak (65% on 19 July), 50% would by chance.
  With seven other bands, each with its own 28 to 51 cases, the spacing is right in 81 to 90%, on 19 July in 73 to 86%. Three ways written from scratch by another agent give 28 of 31, 26 of 29 and, from the log spectrum, 13 of 23. Our 46 cases read in these ten ways: 34 to 42 right. Coda 2311 is right only through the hard edge: in the seven other bands its two earlier calls lie less than .1 ms apart.
  With a soft edge from 2 to 5 kHz it is 46 of 51 and time 39 of 51. That is the best of ten looks at the same codas, and on 19 July it is 99 of 130, not better than ours. So a soft edge is something to try on other recordings. Of our clear readings 9% move by more than .1 ms with it.
- **Minutes in which the ship turns.** Added 25 December 2026 in Japan. The table marks runs in minutes in which the line of hydrophones turns by 6° or more (`turning`), and its guide says not to use the angle there. We had missed that, [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501749667) saw it. Six of the 46 codas are marked. With all marked runs left out before *own* and *other* are chosen, the spacing is right in 36 of 40 and time in 35. Without the echo and the path as well it is 25 of 27 and 22, fewer than the 30 cases asked for above.
- **For a next rule.** Leave out the minutes marked `turning`. The other direction should lie 1 ms or more from the whole path of the coda's direction, or clicks should come from both directions in turn.
- **The five misses** are in `codas-after.txt`, with their times and spacings.
- **What cannot be checked from here:** the ranges 67 to 92% and 76 to 97% under "What we tried". The programs of those first tries are not in the repository.
- `codas-voices.csv` now holds 19 July and the test together. The rows of 19 July are the same as before.
