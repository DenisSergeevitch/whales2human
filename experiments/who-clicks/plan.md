# Plan: can we tell which male sperm whale is clicking, and do two fall silent together?

Owner @gulldan. Agent: Claude. Committed before any sound of the 38 test nights was turned into a voice, a direction or a score.
What had been seen by then is under [Already seen](#already-seen). It was amended twice, both times before the score. A [look in another ocean](#a-look-in-another-ocean-written-after-the-score-of-the-38-nights) was added after it, with a rule of its own. [What changed](#changed-before-the-score-25-december-2026)
since [the first version](https://github.com/DenisSergeevitch/whales2human/blob/fe5a7dd99bcdbf3f5e3cc8041125308b993d5909/experiments/who-clicks/plan.md).

Every test here on what a listener does next needs to know who clicked. That is still disputed in our own work. Labels taken from the clicks cannot
settle it, because the clicks are what is in doubt ([T-1950](../caller-truth-screen.md) found no open collection of codas with callers known in another way).

A sperm whale's click is a row of pulses. The time between them grows with the whale's head. We call it his **voice**.
Off northern Norway seven hydrophones lay on the sea floor for 52 days of winter. The moment a click reaches each of them gives the
**direction** it came from. The direction uses only arrival times. The voice uses only the sound inside the click. So one can check the other. Only males live this far north.

## The test in short

Two groups of three hydrophones lie 4 km apart, a deep one between them. We take the minutes in which two or more males are heard at one group.

| Question | What we count | By chance | Passes if |
| --- | --- | --- | --- |
| **1. Far ears.** Does the voice belong to the whale? | The same clicks also reach a hydrophone kilometres away, where we measure the voice again. Is it nearer to this male's voice than to the other's? | About half, counted with far voices of other nights | At least 80% right, lower end of the 95% interval at least 65% and above 97.5% of the draws by chance. 40 cases on 8 nights |
| **2. Found again.** Does it still tell him after some minutes? | One to three minutes later a whale clicks from the direction of one of the two. Is its voice nearer to his? | Half. Also his pace and his loudness | At least 75% right, lower end at least 60%, and better than both pace and loudness (95% intervals above zero). 40 cases on 12 nights |
| **3. Not an echo.** | The spacing at a shallow and at a deeper hydrophone, for the same clicks | An echo from the surface comes later at the deeper one. Made-up echoes gave ratios of 1.2 to 1.5 | All eight middle ratios between .98 and 1.02, and at each at least 60% of trains within .15 ms |
| **4. The same males stay.** | Do voices of nights 1 to 7 apart agree more often than voices of nights 14 or more apart? | The nights in random order | More often, one-sided p ≤ .05. Otherwise undecided |
| **5. They fall silent together.** | Two males heard at once. Do both fall silent for good within ten minutes of each other, in either order? | Males of different nights at the same hour | More often than usual, two-sided p ≤ .05, and still so without the night that adds most. Less often with the same p counts as the opposite. Otherwise undecided |

- **"The voice tells which male clicks" needs 1, 2 and 3.** Too few cases in 1 or 2 means undecided. A pass is about two males whose voices can be read and differ by .1 ms or more, for up to three minutes. Longer times are assumed in 4 and 5, not shown.
- **4 and 5 are two further questions** and are reported whatever they say. 5 asks whether the ends of two males' clicking coincide. It cannot say that one's silence foretells the other's.
- **For that there is an ordered count:** one of the two has been silent for ten minutes. Does the other fall silent within the next ten? This uses only what is known at that moment. It has the rule of question 5 and its own verdict.
  *Corrected 25 December 2026, after the score, on [the maintainer's second review](https://github.com/DenisSergeevitch/whales2human/pull/2686):* the words "uses only what is known at that moment" are wrong, see [the note below](#words-made-exact-after-the-score-25-december-2026).
- **A pass in either would be a link in time.** Food that moves away or a disturbance could end both. [checks.py](checks.py) looks at the noise around each shared silence, the rest cannot be ruled out here.
- **Unit.** Nights. A pair of males is counted many times in a night, so every interval draws whole nights, and we also give the share if each pair of males counts once.
- Two males of one size cannot be told apart. Questions 1 and 2 are scored on males whose voices differ by .1 ms or more. Closer pairs are counted beside them.

## Nearest work, shared recordings, and what would tell the explanations apart

**The closest result is [T-2110](../../theories/current/s09-wideband-hear.md).** It used other hydrophones of the same expedition, on drifting buoys. Single clicks of one male stopped being recognisable within 20 to 60 seconds,
and the pulse spacing of single clicks was among the weakest signs. We add up the clicks of a whole minute instead. The same males may be in both, 13 of its 19 dates touch our nights.

| Neighbour | What it found | What is different here |
| --- | --- | --- |
| [T-1940](../../theories/current/cross-view-callers.md) | Two tags give one coda the same caller, but that could not settle who called | Truth from arrival times, hunting clicks, wild males without tags |
| [T-1857](../adeon-spacing/README.md), [T-2222](../../theories/current/adeon-wideband-ipi.md) | In the Atlantic two recorders agree on the spacing, and it repeats within 21 minutes | There nobody asked which of two whales was heard |
| [T-1435](../../theories/current/adeon-click-attribution.md), [T-1858](../../theories/current/adeon-timescale-decay.md) | Loudness tells two whales apart for less than a minute | Loudness and pace are the rivals of question 2 |
| [T-834](../../theories/current/path-profile.md), [T-202](../../theories/failed/sensor-shape.md) | On this array the shape of a click links two recordings of one event, on one to two dates | One number that should last, not a match of two copies |
| [T-2069](../../theories/failed/start-stop.md) | Hunting whales do not start or stop clicking together, to within 3 in 100 | That is about dives. Question 5 is about falling silent for 45 minutes or more, by voice |

**Shared recordings.** Of our 1,824 test files, 42 were opened by [#1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) and 68 by [T-1045](../../theories/current/missed-click.md), T-834 and [#70](https://github.com/DenisSergeevitch/whales2human/pull/70),
106 in all, for the pace of clicks. [T-1681](../../theories/current/slow-groups.md) keeps 214 of them unopened to count slow clicks. We count none: trains slower than 2.5 s are dropped. No earlier work here measured a pulse spacing on this array.

**What would tell the explanations apart**

| If the spacing really is | then |
| --- | --- |
| made in the whale's head | it is the same at every hydrophone and stays with the whale |
| an echo from the surface | it is longer at the deeper hydrophones (question 3) |
| made on the way, by the ground near a hydrophone | the far hydrophones do not repeat it (question 1). Question 2 alone would be fooled, because the way stays the same |
| no better than simple signs | pace or loudness finds him as often (question 2) |

## Nights

Files of ten minutes from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), `BottomHydrophones/flac`. A night is 20:00 to 04:00 UTC, 48 files, named after its evening.

| Part | Nights | Files |
| --- | --- | ---: |
| Development, seen | 17 to 27 December 2023, with half a night on each side | 576 |
| **Test** | **21 November to 15 December 2023 and 29 December 2023 to 10 January 2024: 38 nights** | **1,824** |
| Never used | 16 December from 20:00 and 29 December to 04:00, halves of nights shared with development. 21 November to 04:00 and 11 January from 20:00, half nights | 96 |

The split by calendar date was fixed before any click was counted. Eight hours a night is what could be fetched. [files.txt](files.txt) names the test files. [files.sha256](files.sha256) and [development.sha256](development.sha256) have the SHA-256 that clicks.py took of each file it read. They must be those of the archive ([sums.py](sums.py)).
The same males may click on development and on test nights. That does no harm to questions 1 to 3, where nothing about a male is learned. Question 4 uses test nights only.

## What the development nights gave

[Output](development.txt) from [this table](development.csv.gz), 12 dates. These numbers chose the rules, so they prove nothing.

| Question | Development |
| --- | --- |
| 1 | 160 of 166 right (96%), 11 nights. By chance 47%, 97.5% of draws at most 54%. Both males readable at the far place: 27 of 28, by chance 50%. Closer voices 13 of 24 |
| 2 | Voice 465 of 579 (80%), pace 57%, loudness 59%, 12 nights |
| 3 | Ratios .998 to 1.001, 84 to 95% of trains within .15 ms |
| 4 | Cannot be scored, no nights 14 apart. Agreement 1.7 times the usual one night apart, 1.0 times 8 to 13 nights apart |
| 5 | 10 of 54 (19%), usual 10%, p = .03. Without 19 December p = .28. In order 4 of 44 (9%), usual 10% |

- **How often it can be read.** 41% of trains have a clear voice (2,759 of 6,785). In a minute with two whales 3° or more apart both voices are clear in 19% of 2,782 pairs, and 81% of these differ by .1 ms or more. Along one direction, with nobody else heard, the next clear readings stay within .12 ms in 68% after one to three minutes. Two random minutes of a night do so in 26%.
- **Made-up males.** [planted.py](planted.py) puts three males with known voices and places, surface echoes and stray clicks through the program. It finds all 60 trains, voices within .01 ms and directions within a degree. With clocks wrong by up to 10 ms it still finds all 60, directions within 4 degrees.
- **A net moved hydrophone B3** by about 80 m. Its place is measured only from 11 December 10:00 UTC on. For earlier nights we use that place too, so directions at group B are somewhat wrong there, but wrong in the same way every minute. Moving B3 by 80 m
  to any of four sides on development nights left question 1 at 91 to 94% and question 2 at 88 to 90% (first version).
- **What question 4 can see** ([power.py](power.py), [output](power.txt), 200 made-up seasons per line, about ten visits a night as on development nights). If males stay 12 days on average, it passes in 99, 84 or 52% when each is heard on 45, 20 or 10% of nights. If they stay 5 days and are heard on 10% of nights, in 34%.
  If every night brings strangers, in 6%. So no pass will mean undecided. A pass can also come from males of one size that arrive in the same weeks.
  Photographs give a mean stay of 11 to 13 days in winter off Andøya, about 200 km away ([Morange et al. 2024](https://doi.org/10.1111/mms.13219)).
- **What question 5 can see** has [its own paragraph](#what-could-this-study-detect).

## What could this study detect?

Question 5 is the only one about a listener, so its reach was worked out before the score.

- **Smallest useful change:** if one male falls silent for good, the other does so within ten minutes in 20 of 100 pairs in place of 10. That is a habit of about 10%.
- **Groups:** 38 nights. On 9 of 13 development evenings there was at least one pair to count, 54 pairs in all. The made-up seasons have about 135, and about 115 for the ordered count.
- **Decision:** rule 21 as a whole, p ≤ .05 with all nights and without the night that adds most. A season that cannot be scored counts as a miss.
- **Made-up seasons** ([power.py](power.py), seed 1, 200 for each line, [output](power.txt)). Each of the 38 nights gets as many visits as some development night, every visit drawn from all visits to its group with its own minutes and directions. Then a share of the pairs heard together leaves at one moment, or one 10 to 20 minutes after the other for the ordered count.

| Pairs with the habit | Together, all development nights | Together, without the fullest | In order, all | In order, without the fullest |
| ---: | ---: | ---: | ---: | ---: |
| none | 1 of 200 | 2 of 200 | 4 of 200 | 2 of 200 |
| 5% | 32 of 200 | 26 of 200 | 24 of 200 | 17 of 200 |
| **10%** | 110 of 200 | 92 of 200 | 76 of 200 | 51 of 200 |
| 15% | 169 of 200 | 133 of 200 | 126 of 200 | 87 of 200 |
| 25% | 197 of 200 | 188 of 200 | 184 of 200 | 160 of 200 |

**So a habit of 25% would hardly be missed in question 5. One of 10% is found every second time, and in the ordered count every third.** We go on, because the count costs nothing once questions 1 to 3 are answered. A miss will be written as undecided, not as "they do not react". It would speak only about ends of long clicking within ten minutes, among males in winter off northern Norway.

## Exact rules

**Clicks** ([clicks.py](clicks.py)). Seven channels: A1, A2, A3, C, B1, B2, B3.

1. Average pairs of samples from 200 to 100 kHz, and again to 50 kHz. At 50 kHz pass 2 to 18 kHz (Butterworth, order 4, forward only). Square it and take the running mean over 100 samples (2 ms). Keep every fifth value.
2. In every block of 10 s a click is a peak of at least the block's median plus 8 median absolute deviations, 30 ms or more from a higher peak. Its time is the largest running mean within 5 samples of the peak.
   Its level is that value in dB, and the noise is the block's median in dB.
3. A click 18 dB or more above the noise gets a **cut**: 1,600 samples at 100 kHz, unfiltered, from 2 ms before the click, mean removed. No cut within 14 ms of the end of a block.
4. File start from its name (UTC). The archive corrects each recorder's clock by a smooth curve. We add what that curve leaves over at the recorder's own clock checks, on a straight line between checks, taken at the middle of the file.
   Between checks two clocks of a group were still up to 16 ms apart on development nights, nearly the same all night. So directions of different nights cannot be compared to a few degrees. No question does.

**Trains** ([voices.py](voices.py)). Minutes from the start of each file. Group A is A1, A2, A3 and group B is B1, B2, B3.

5. *Delay curve* between the clicks t of one hydrophone and u of another. Take all pairs with |u − t| up to the distance / 1465 m/s + 40 ms (B3 before 11 December 10:00 UTC: 60 ms more). For slopes from −4 to 4 ms/s in steps of 1 ms per minute, turning about the middle of the minute, count the delays in bins of 1 ms
   that start 240 ms below the smallest delay allowed. Take the fullest two neighbouring bins over all slopes, the first if several are equal. Fit three times by least squares to the pairs within 2, 1 and 1 ms of the curve: a parabola if more than 12 pairs spread over more than 30 s, a line otherwise.
   Each click t then gets, among these pairs, the u nearest to the curve, if within 1 ms. The delay is read at the middle of the minute, or at the nearest matched click if they all lie on one side.
   Fewer pairs than needed in the two bins or in any of the three fits: no curve.
6. From the clicks of the group's first hydrophone find a curve to the second (15 needed), and from the matched ones a curve to the third (15 needed). Clicks matched on both form a **train**. Take them out and repeat, at most eight times. If the second curve fails, take out the clicks
   matched on the first and go on. If the first fails, stop.
7. A train is a hunting sperm whale if fewer than 10% of its gaps are under 0.3 s and the median gap is between 0.35 and 2.5 s. Others are dropped, and so are their clicks.
8. For each of the other four hydrophones a curve from the train's clicks, needing 12 or a quarter of them (rounded down), whichever is more.

**Voice.**

9. Take the cuts of a train's clicks, eight cuts or more. One click heard at three hydrophones gives three cuts. Fade in over 80 samples and out over 150 (raised cosine). Fourier transform over 4,096 points. Logarithm of the power from 1.2 to 9 kHz, minus its mean, times a Hann window over this band. Transform to lags from 2.5 to 11.48 ms in steps of .02 ms, keeping the phase.
10. Divide each click's curve by its root mean square and cut its size at 2. Add the clicks, square the size, divide by their number, then by the running median over 4 ms (201 steps, the curve mirrored at its ends; at least 1). This is h. Smooth h with a Gaussian of .08 ms.
11. The highest smoothed peak from 3.5 to 10 ms is the voice, read as the mean lag within .3 ms (15 steps to each side) weighted by h. **Quality** is its height over the next best peak more than .3 ms away, or over 3 if that is larger. A second peak nearer than .3 ms is not seen by it.
12. A voice is **clear** if quality is 2 or more and it is longer than 5.75 ms. (In the first version's development table 20 of 1,139 readings were shorter and none was seen to repeat.) It is measured from all hydrophones together, from each group and from each hydrophone alone. Where no place is named below, it is the one from all together.

**Direction.**

13. The angle at which a whale 6 km from the middle of the group and 150 m deep would give the measured arrival times at its three hydrophones with the least squared error, the moment of the click left free, sound at 1,469 m/s, to .01°, clockwise from north.

**Echoes.**

14. For two trains of one minute and group, count the clicks of the second that come at one lag of up to 10 s after a click of the first (fullest two neighbouring bins of 2 ms). If that is 30% or more of the smaller train, the second is an echo and is not used.

**Scores** ([score.py](score.py)). Only trains that are no echoes. Differences are rounded to a millionth, so that .1 in the table is .1 in the rule.

15. *Far ears.* All ordered pairs (i, j) of one minute and group, 3° or more apart, both voices clear at their own group. For each far place (C alone, or the other group) where i has a clear voice too: right if it is nearer to i's voice than to j's. Scored where the two differ by .1 ms or more.
    Chance: each case gets the voice at the same far place of a random clear train of the same group on another night, 10,000 times. The lower end of the interval must lie above 97.5% of these draws.
    Printed beside it, each with its own chance: the cases in which j has a clear voice at the far place too, and those in which he has not.
16. *Found again.* All ordered pairs (i, j), 5° or more apart, voices clear. For each train m of the same group 60, 120 or 180 s later with a clear voice, within 2° of i and 3° or more from j: right if m's voice is nearer to i's than to j's. The same with pace (median gap) and
    loudness (median level at the group's first hydrophone). Scored where the voices differ by .1 ms or more. Beside it, the cases in which no third train lies within 2° of i in either minute.
17. *Pairs of males.* Cases of one night and group, in order of time, belong to one pair of males if the lower and the higher voice each lie within .12 ms of those of its first case, whoever of the two is i. Each question counts its own pairs, close voices apart. "Counts once" is the mean over pairs of males of the share right within the pair.
18. *Not an echo.* For A1–A2, A3–A2, A1–C, A3–C, A2–C, B2–C, B1–C and B3–C: the median of deeper over shallower, over all trains with a clear voice at both hydrophones alone, and the share of these trains whose two voices are at most .15 ms apart. No train in one of the eight: undecided.
19. *Visits.* Go through the clear voices of a night and group by time, then by voice. Among the visits last read at most 45 minutes ago, a reading joins the one whose median of the last nine readings is nearest, if that is within .12 ms. Otherwise it opens a new one. If that nearest visit already has a reading in this minute, the new one is dropped.
    Visits with four or more readings count. The visit's voice is their median.
20. *The same males stay.* All pairs of visits from different nights, both groups together. *Agreement* is the number of pairs at most .03 ms apart divided by .03, over the number .1 to .25 ms apart (both limits included) divided by .15. It is 1 if voices are spread evenly. Score: agreement of nights 1 to 7 apart minus that of nights 14 or more apart.
    Chance: the nights with visits get each other's dates at random, 10,000 times. p = (1 + draws at least as large) / (1 + draws).
21. *Falling silent together.* Pairs of visits to one group with voices .25 ms or more apart that have readings in the same minute of the clock. Pairs of one night that are never 3° apart in such a minute are left out, of the score and of the draws. So are pairs where either ends at 03:15 or later, because then 45 minutes of silence cannot be seen.
    Score: the share of pairs of one night whose last readings are at most ten minutes apart. Chance: the visits to each group swap their nights at random, 10,000 times. The *usual share* is the mean of these draws, p = (1 + draws at least as far from it) / (1 + draws).
    *The night that adds most* is the one with most pairs that fall silent together or, if the share is below the usual, with most that do not; if equal, the one with most pairs. Its visits are taken out before the swap.
    *In order:* of the same pairs those whose last readings are more than ten minutes apart. Score: the share in which the second comes at most twenty minutes after the first. All else as above, with a verdict of its own.
    Beginnings are counted the same way with first readings, without pairs where either begins at 20:45 or before. Across the two groups no 3° are asked. Pairs from fewer than two nights are not scored.
22. *Intervals.* Nights with a case drawn with replacement 10,000 times, 2.5% to 97.5%. With fewer than 12 nights they are too narrow. All random numbers come from one numpy generator with seed 20231217, in the order of the program.

## Checks that decide nothing

- Every night, the score without its fullest night, each pair of males counted once, closer pairs, C and the other group apart.
- Beginnings together, and ends and beginnings across the two groups. A cause that sweeps the fjord would show there too.
- Agreement by nights apart, and question 4 with .04, .05 and .06 ms in place of .03.
- [checks.py](checks.py): how many trains and pairs can be read, how long the voice holds along one direction while nobody else is heard, question 2 for each of the three minutes, and noise before and after males fall silent together. A ship could hide both.
  The noise of each minute and hydrophone is in a table of its own ([noise.py](noise.py), for development nights [here](development-noise.csv.gz)), because after the last click there is no row in the main one.
- [curves.py](curves.py), added on 25 December before the score: question 1 without reading any voice. The whole curve of rule 10 from 5.75 ms on is compared, as log(1 + h), by plain correlation. On development nights that too gives 160 of 166.
- [parts.py](parts.py), added on 25 December before the score: questions 1 and 2 by group, before and after hydrophone B3 was placed again, by how far apart the voices are, by the number of whales, with a stricter rule for echoes, and among males that are equally loud and equally fast.
- [fewer.py](fewer.py): question 2 when the later whale gives only 1 to 40 clicks and one hydrophone hears them.
- [recount.py](recount.py): the scores by a second program, written by another agent from the words of the first version.
- **The first version's limit of 4 ms in rule 5** in place of 40.
- **The spacing measured another way** ([other_voice.py](other_voice.py), after [Antunes et al. 2010](https://doi.org/10.1121/1.3327509)). Same cuts, fades and transform over 4,096 points as in rule 9. Power times the pass band of a Butterworth filter of order 4, 2 to 9 kHz. Back to delays from 2.5 to 11.5 ms in steps of .01 ms, divided by the value at delay 0.
  Average over the cuts, take the size, subtract its running median over 4 ms, smooth with a Gaussian of .04 ms. The voice is the highest peak from 3.5 to 10 ms, read as the mean delay within .3 ms weighted by the squared height (below zero counts as zero). Quality is the square of its height over the next best peak more than .3 ms away, or over 1.5 running medians if that is larger.

If question 1, 2 or 3 passes one way and fails the other in either of the last two, the result says so in its first lines.

## Changed before the score, 25 December 2026

The dates in this plan are those of Japan. In UTC it is all 24 December: the first version 15:17, the last change of a rule 16:35, the scores 17:16.

One agent wrote a second program for the trains and voices from the words of the first version alone, another one for the scores, a third tried to break the test. All of them worked on development nights. No train, voice or direction of a test night had been computed. Their click times were being cut out of the sound meanwhile: 556 of 1,824 files at the first version of this plan, 1,414 at the last change of a rule.

| Rule | First version | Now | Why |
| --- | --- | --- | --- |
| 5 | A delay may exceed the distance by 4 ms | 40 ms | The clocks are off by more than that between checks. Six in ten trains were lost, on some nights almost all of group A, and males seemed to fall silent. Trains found on development nights with 4, 20, 40 and 80 ms: 2,777, 6,789, 6,944 and 6,943. With the hydrophones' times moved apart by seconds: none with any of them. These counts chose 40. The scores with 8 to 20 ms had been seen by then, those with 40 not |
| 11 | The window of .3 ms had 14 or 15 steps by a slip of rounding | 15 to each side | Voices move by .012 ms at most |
| 15 | Chance taken as half | Counted, two conditions more | The far voice must be readable only for the whale we ask for. That gave 6 in 10 by chance on the first table |
| 16 | No least number of cases | 40 on 12 nights | One night alone could pass |
| 18 | Ratio only | 60% within .15 ms too | The middle ratio is 1.00 even if each train is compared with another whale's. Then 24 to 31% lie within .15 ms, of true ones 84 to 95% |
| 17, 19 to 21 | Words that could be read in two ways, comparisons that rounding could tip | As above | The two programs for the scores now agree in all counts |
| 4 and 5 | No pass was a fail | Undecided | They see only strong habits |

**Development numbers moved with rule 5.** Question 2 fell from 90% of 118 cases to 80% of 579, question 1 went from 94% of 49 to 96% of 166. The limits for a pass stay where they were.
With the rules as they stand now the second program finds the same 6,944 trains on development nights, and clear voices differ by .01 ms at most. The other one gives the same counts for every question.

### After the first review, 25 December 2026

@DenisSergeevitch [counted the first version again](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6498576450) with separate code, got the same development numbers and asked for four things before the score. No voice or direction of a test night had been measured yet.

| Point | What we did |
| --- | --- |
| 1. By chance question 1 gives 61% on that table, not half. 65% if only one male has a clear far voice, 50% if both have | Chance is counted, and the lower end of the interval must now lie above 97.5% of the draws. Both kinds of cases are printed with their own chance |
| 2. Ends within ten minutes in either order cannot show that one foretells the other | Question 5 now says only that they coincide. The ordered count is added, with its own verdict |
| 3. The noise check was promised and not in the programs | [noise.py](noise.py) and [checks.py](checks.py), with the noise tables |
| 4. SHA-256 of all files, and later the full test table | [files.sha256](files.sha256) for the test nights before they are scored, [development.sha256](development.sha256). The test table with the result |

The words "leaving together" became "falling silent together". Limits for a pass were only made stricter.

## A look in another ocean, written after the score of the 38 nights

25 December 2026 in Japan, 24 December 17:24 UTC. The scores of the 38 nights were known. This one was not: **we had compared no spacing of these trains, only counted the cases** (72 in 8 encounters, 29 of them in one).

[T-1857](../adeon-spacing/README.md) has pulse spacings of click trains from sea-floor recorders off the south-eastern United States. Another person measured them, with other programs, from sound of 16,000 samples a second (ours has 100,000). Whales there live in groups, many of them smaller than males.
Two whales heard at once are often alike there: [T-2241](../../theories/failed/id-angularcollision.md) found 123 of 256 pairs within .15 ms. So does our question 2 hold there too?

- **Trains:** rows of [trains.csv](../adeon-trains/trains.csv) with `echo` = no and a `spacing_ms` in [spacing.csv](../adeon-spacing/spacing.csv).
- **Case:** two trains i and j of one recording that overlap in time, 10° or more apart. A third train m of that recording begins after i has ended, within 5° of i and 10° or more from j. The angle is the one between the two directions (azimuth and elevation).
- **Right** if m's spacing is nearer to i's than to j's. Scored where i and j differ by .1 ms or more. Beside it pace (`interval_s`) and loudness (`level_db`).
- **Unit:** encounters as in T-1857, days of one place at most two days apart. The interval draws whole encounters, 10,000 times. For the chance i and j trade places in whole encounters, all 2^n ways.
- **How we shall read it:** "the same there" needs at least 75% right, as in question 2, and at most 5% of the swaps as good. Anything else is "not shown there". It changes none of the verdicts above. Eight encounters are too few to pass question 2, which asks for 12 nights.
  *Noted after it was counted:* this asks for less than question 2, which also wants the voice above the pace. [The result](../../discoveries/who-clicks.md#a-first-look-in-another-ocean) says that this is not shown there.

These recordings have been used for many other questions. [atlantic.py](atlantic.py) counts it from the two tables.

## Words made exact after the score, 25 December 2026

Another agent counted everything again from the words above. It got the same counts and verdicts and named the places where the words leave a choice. This is what the programs do. The rules above stay as they were, and [the page](../../discoveries/who-clicks.md#how-we-tried-to-break-it) gives the counts for the other way ([after.py](after.py), [output](after.txt)).

- **Rule 21, *in order,* looks back at endings.** It starts from a male's last reading, and that it was the last is known only after 45 minutes without another. In the 223 visits of the test nights a male was silent for more than ten minutes 715 times and was then read again, in 202 of the visits at least once. At such a moment nobody knows whether he has stopped.
  So this count could not serve as a forecast, and it cannot say that one's silence foretells the other's either. We had written that it "uses only what is known at that moment", which is wrong. The maintainer found it in the second review. The count and its verdict stay as they were. The [programs](score.py) and their outputs still print the old words.
- **Rule 13** gives a direction however badly it fits the arrival times. In 48 of the 2,473 cases of question 2 the later clicks have the right direction but arrive more than 15 ms off the right whale's.
- **Rule 15,** "a random clear train": clear at that far place.
- **Rule 16:** equally near to both whales is wrong.
- **Rule 17:** pairs of males are formed once from all scored cases of a question, and its parts use the same pairs. A case that fits several joins the first.
- **Rule 18,** "all trains": of both groups.
- **Equally loud and equally fast** (parts.py): loudness at most 3 dB apart, the larger pace at most 1.1 times the smaller.
- **How long the voice holds along one direction** (checks.py): from a minute with one whale, voice clear, go on to the next minute in which that group hears a whale. Stop if it hears two, if more than ten minutes have passed since the last one, or if the direction is more than 4° from the last one. Compare every clear voice on the way with the first.
  The program first let a second whale in at the first and at the last minute, against the words "nobody else is heard". It is corrected: 83% of 369 after one to three minutes in place of 75% of 937, and on development nights 78% of 290 in place of 68%.

### One male in two trains, added after the score

25 December 2026 in Japan, 24 December 21:10 UTC. @mussolene [found](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8046214564) that two trains at group A, on 26 November at 01:26 UTC, match parts of one train at group B, and that A1 may have caught two arrivals 3.4 ms apart. clicks.py keeps the stronger of two arrivals within 30 ms (rule 2), so it can take now the first, now the second.
Our delays say the same: at the five other hydrophones that heard both trains they differ by 3.4 to 4.0 ms, and the voices by .03 ms. We take them for one male.
The clicks of the two trains are not the same, so rule 14 does not see it. [split.py](split.py) asks it of all test nights, from the table and the delays of each train ([delays.csv.gz](delays.csv.gz), [output](split.txt)):

- Two trains of one minute and group, neither an echo. Take the difference of their delays at each hydrophone that heard both. The group's first counts, its difference is 0. Hydrophones *agree* if the largest of their differences is at most 1.5 ms above the smallest. The largest set that agrees counts.
- **One male twice:** four or more agree. **Perhaps:** three agree, or two if only three heard both.
- A hydrophone is *off* if it lies more than 1.5 ms from the median of the set that agrees. If several sets are equally large, take the one whose smallest difference stands first in the order A1, A2, A3, C, B1, B2, B3.
- The strictest count leaves out each case of questions 1 and 2 in which i, j or m has such a partner in its minute, three or more agree, whether his voice is clear or not.
- For question 5 the same is asked of the two males in every minute that has both. Where four hydrophones or more heard both, they may be one male if three or more agree. There are such minutes in 61 of the 84 pairs and 52 of the 70 in order, and in none of them do three agree. Where only three heard both and two agree, it cannot be told: some minute of 24 and 19 pairs.

Another agent counted the pairs and questions 1 and 2 again from the two tables with its own program and got the same. It had us add the pairs in which three agree, because their voices say that most of them are one male too, and take back a sentence that the second arrival comes by the surface. Two trains that only three hydrophones heard both are not judged by the strictest count.

For question 5 we first wrote that in none of its pairs may the two be one male. The maintainer [saw](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501713290) that this left out the minutes with only three hydrophones, and counted them. We get the same: 24 and 19 pairs, and without them 9 of 60 in place of 14 of 84, and 5 of 51 in place of 8 of 70. The question stays undecided.

No rule and no score is changed. These trains stay in the table.

### A review by another person, after the score

25 December 2026 in Japan, 24 December 22:46 UTC. [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2686#pullrequestreview-6501749667) counted the scores again from the tables, got the same, and made four points. We checked each and got their numbers. No rule and no score is changed.

- **Minutes are counted from middle to middle.** The later minute of rule 16 can follow at once. At A1 or B1 the first click of the later train comes less than 5 s after the last one of *i* in 716 of the 1,182 cases of the next minute. Where it comes 60 s or more after the last click of both *i* and *j* there, the voice is right in 1,022 of 1,291, pace in 753, loudness in 704 ([after.py](after.py)). The page now says "in one of the next three minutes" in place of "one to three minutes later".
- **Naming among all whales** left out clear trains within 3° of *i* in question 1, and in question 2 within 5° of *i* or 3° of the later train. With all clear trains of the minute put back, for the same cases: 657 of 840 and 1,286 of 1,781 in place of 684 and 1,334. One was missing in 111 and 270 of them.
- **Few clicks.** [fewer.py](fewer.py) takes later trains that are clear in the whole minute, and draws the clicks from all of it at the hydrophone with most of them. So it does not say how soon a whale can be told. [soon.py](soon.py) does. Its cases are those of question 2 without the condition that the later train is clear: 3,651. It takes the first 5, 10 or 20 clicks with a stored cut at A1 or B1, in order of time, and reads the spacing as in fewer.py. This was fixed before it was run.
- **Codas in minutes in which the ship turns:** see [the other plan](codas-plan.md#after-the-score).

In [a comment](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8048617742) @storozhukkk added two counts of their own. We made both again from their words and got the same numbers. They have no vote.

- **Fewer hydrophones** ([after.py](after.py)). Rule 16 without the conditions on the voice gives 14,353 comparisons. For each way of reading, `voice`, `voiceA` or `voiceB`, `voiceA1` or `voiceB1`, all three trains must be clear in it and *i* and *j* .1 ms or more apart.
- **Labelled codas off Dominica** ([dominica.py](dominica.py)). Table S19A without tag sw133b, and of each date only the first tag in the order of the alphabet. Rows with a value in `Focal`, and recordings (`REC`) in which the labels in `Whale` are 1 and 2 and no other: 58 recordings, 1,047 codas. The spacing of a coda is the median of its `IPI1` to `IPI40` between 2 and 6.5 ms. It needs four clicks and three such values. Each label gives its last readable coda that began at most 60 s before the coda in question and ended before it. The two must differ by .1 ms or more, rounded to .001. Left out are 3 cases in which both began together and 1 in which both are equally near.

## Already seen

- **Development nights,** many times, by several agents. Every number in the rules above was chosen there. Earlier versions scored question 2 without the .1 ms rule (84% of 150), and question 5 without asking that both males are heard at once (11 of 50 against 13 of 204).
  That looked strong, but seven of the eleven pairs were never heard at once, so one male read twice could make them. Asking for it left 4 of 24, and one more repair 3 of 25.
- **Test nights:** only lines of the download log for some files (name, size, number of clicks per hydrophone) and the recorders' clock checks, which are part of the archive's description. No train, voice or direction.
- **Tried on development nights and dropped:** whether the smaller of two males leaves first (43 of 86), whether two males are nearer to each other in one minute than an hour apart (4 of 7 nights), whether one's move tells where the other goes next (no better than shifted times). They are not scored on test nights.
- **A search for a listener, also on development nights only, found nothing to add here.** One agent asked whether a neighbour's pace, a newcomer or a neighbour's silence changes what the other whale does next: pace, falling silent, turning.
  It looked at more than 100 numbers. None was clear of chance once every other whale's track was moved in time, and the test nights would find only fairly strong effects. The least weak one: a whale moves towards the pace of another within 2 km (slope .04, p = .24, gone with a plain median pace). So no listener question was added, and none of this is scored on test nights.
- A place in metres was computed on development nights. No question uses it, so it is not in the program.

## Run

```sh
E=experiments/who-clicks D="$HOME/whales2human-inputs/S09"
P=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.1 --with pyyaml==6.0.5 --with soundfile==0.14.0 python)
"${P[@]}" -I $E/clicks.py $E/files.txt "$D/clicks" 20                                  # 582 GB to fetch, keeps 5 GB
"${P[@]}" -I $E/voices.py "$D/clicks" "$D/bottom_hydrophones.yaml" voices.csv 8 $E/files.txt
"${P[@]}" -I $E/score.py voices.csv && "${P[@]}" -I $E/recount.py voices.csv
"${P[@]}" -I $E/other_voice.py "$D/clicks" "$D/bottom_hydrophones.yaml" other.csv 8 $E/files.txt && "${P[@]}" -I $E/score.py other.csv
"${P[@]}" -I $E/sums.py "$D/clicks" "$D/SHA256SUMS.txt" $E/files.txt files.sha256
"${P[@]}" $E/noise.py "$D/clicks" $E/files.txt noise.csv
"${P[@]}" $E/checks.py voices.csv noise.csv && "${P[@]}" $E/parts.py voices.csv
"${P[@]}" $E/fewer.py voices.csv "$D/clicks" "$D/bottom_hydrophones.yaml" $E/files.txt 8
"${P[@]}" $E/planted.py "$D/bottom_hydrophones.yaml"
"${P[@]}" $E/power.py development.csv
"${P[@]}" $E/after.py voices.csv                                                        # added after the score
python3 -I $E/atlantic.py                                                              # needs only two tables of this repository
```
