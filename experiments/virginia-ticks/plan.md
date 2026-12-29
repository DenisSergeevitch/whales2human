# Plan: who clicks every 1.5 to 2 seconds at Virginia Canyons?

27 December 2026 · @codeproger with Claude Code (Claude Opus 5.6) · stage `SENDER` (who makes the sound) · asked by [T-3642](https://github.com/DenisSergeevitch/whales2human/pull/3642) ·
written before the sound of any slow train at Virginia Canyons was opened for this question, and before its click tables were counted

## The question

T-3642 asked whether the whales around it foretell where a hunting whale goes next. 38 of its 1,344 forecasts contain a train of clicks that ticks every 1.5 to 2 s, 30 of them at Virginia Canyons.
Without them the slope falls from +0.23 to +0.10. Hunting sperm whales mostly click every 0.4 to 1.2 s. **Are these trains sperm whales, other animals or a machine?**

An answer decides whether such trains belong in a table of hunting sperm whales, here and in the other studies on the [T-2986](../../tools/whale-minutes.md) tables. It says nothing about meaning or about listeners. This is an exploratory study of who the sender is.

**Closest result.** On 26 December @abarsegov with OpenAI Codex posted [two checks of these trains](https://github.com/DenisSergeevitch/whales2human/pull/3642#issuecomment-8104456340) from the click tables: no listed click halfway between the slow ones (4 of 1,542 gaps), and no train of 39 keeps one precise clock.
They name what is missing: the sound before click detection, next to an ordinary train of the same recorder. That is this study. It shares their recordings and dates. **The observation that separates the explanations is the row of pulses inside a click**, which among the animals here only sperm whales make.

## What we knew before writing this

- The list `odd-trains.csv` of T-3642: recordings, bearings and intervals. Most are from March to June, often two slow trains at once.
- From the review of T-3642, three examples: centre of the spectrum 2.2 to 2.7 kHz, arriving 6 to 16° from the horizon, no copies of each other at a fixed delay.
- Both checks of @abarsegov. We do not repeat them.
- [T-1978](../adeon/length-after.txt): 75 whales at Virginia Canyons with clear pulses 3.6 to 5.2 ms apart. [T-3170](../../discoveries/coda-makers.md): something there also makes rows of clicks that slow down, maker unknown.
- Gordon et al. 1992 ([report](https://dxcprod.doc.govt.nz/globalassets/documents/science-and-technical/sr52a.pdf), figure 18): male sperm whales off Kaikoura have a small second group of intervals at about 1.45 to 1.9 s, with a dip near 1.4 s (read off the drawing). This makes sperm whales the likeliest answer in our eyes.
- The echosounder on the same lander pings every 3 s in the 12 minutes of the hour in which the recorder sleeps ([BOEM 2022-047](https://espis.boem.gov/final%20reports/BOEM_2022-047.pdf), table 4, and its settings files). We found no other machine that fits 1.5 to 2 s at 2 to 8 kHz.
- All numbers in [`results/controls.txt`](results/controls.txt), from other places.

## The trains

From the click tables, with the tracker of T-3642 unchanged (half minutes, a window of 5°, at least 10 clicks, steps up to 4°, clicks within 0.3 s of a louder one dropped).
A train has at least 3 half minutes and 40 clicks, and at least half of its neighbouring intervals differ by less than a fifth. Only recordings whose clicks fit the array (`fit` 70 or more).

- **Slow trains: median interval 1.5 to 2.0 s at VAC2018-510 and VAC2019-510.** All of them, not only those in the list of T-3642. Trains of 2 to 3 s are told apart and do not vote. VAC2018-506 (one recording in the list) is out: 8 kHz sound cannot show the pulses.
- **Usual trains, for comparison:** for each slow train the two nearest in time with an interval of 0.35 to 1.4 s, same recorder, at most 30 days away, loudness within 3 dB, at least as many clicks. They are measured on as many clicks as the slow one.
- **Trains of others:** all even trains in up to three recordings a day on days when JASCO marked pilot whales and no sperm whale (Blake Escarpment, Savannah Deep): 87 trains, 22 days.
- **Copies:** if at least half of the clicks of a train repeat another train of the recording at one delay (up to 6 s, within 20 ms), only the louder one counts.

## The measurement

**Pulses.** The rule of [T-1978](../adeon/length.py) unchanged: the averaged cepstrum has a peak at 1.9 to 9 ms, 6 times higher than the scatter, on which both halves of the clicks and three of four hydrophones agree. We apply it in two bands, 1.8 to 7.4 kHz and 0.6 to 7.4 kHz, and a train is *clear* if either passes.

| Controls | Clear pulses |
| --- | ---: |
| Slow trains, Northeast Channel | 17 of 25 |
| Usual trains, Northeast Channel | 20 of 25 |
| Days of sperm whales, Blake and Savannah | 19 of 39 |
| **Days of pilot whales** | **13 of 87** |

**Machine.** Neighbouring intervals differ by less than 0.5%, or the longest unbroken run keeps an even beat to 5 ms. None of 176 control trains does.

**Every second click lost.** We line up the four hydrophones on the direction of the train and compare the loudest moment halfway between two clicks with those at 0.3 and 0.7 of the gap. Above 2 dB a lost click stands there. In trains from which we took out every second click this finds 49 of 50 at the Northeast Channel, and 1 of 50 in the untouched ones.

## Reading, fixed now

**Question 1, the only one with a verdict.** Let *s*, *u*, *o* be the shares of trains with clear pulses among slow, usual and other trains. The share of sperm whales is (*s* − *o*) / (*u* − *o*), with a 95% interval from 4,000 draws of whole days (seed 2).

- lower end above 0.5: **sperm whales make most of them**
- upper end below 0.5: **most are made by somebody else**
- more than half are machines by the rule above: **a machine makes most of them**
- otherwise: **undecided**, also if usual trains are no clearer than those of others in over 2.5% of the draws

**Beside it, without a verdict on who it is:**

2. Is the pulse spacing larger than in usual trains (larger whales)? Yes or no only if the 95% interval of the ratio leaves out 1.
3. Were clicks lost? If more than half of the slow trains stand above 2 dB halfway, they are ordinary whales heard every second time.
4. How many slow trains have a half minute at the usual pace (under 1.4 s), as at Kaikoura, and how many get faster?
5. Question 1 without the day with most trains, and the highest false rate *o* at which the verdict still holds.

## What could this study detect?

Trains drawn from the controls, two a day, 200 draws each, the full rule ([`controls.txt`](results/controls.txt)). With 40 slow trains it reads "sperm whales" in 74% of draws if all are, "somebody else" in 100% if none is. If half of them are, it says "sperm whales" in 0% and "somebody else" in 10%.
With 20 trains the first number is 50%. So **"undecided" is a likely outcome and would not speak against sperm whales.** We do not know the number of slow trains yet. We accept this because the sound is at hand and the outcome cannot be made better by waiting.

## What can go wrong

- **Same clarity assumed.** The share takes for granted that the pulses of a slow sperm whale are as easy to see as those of a usual one. At the Northeast Channel they are nearly so (68% and 80%), but who clicked there was not seen either.
- **An echo from the surface** can look like a second pulse if the caller is shallow and far. The recorder lies at 212 m, later 257 m, where such delays reach 2 to 9 ms. At Blake it lies deeper, so days of pilot whales there may show fewer such echoes. Point 5 says how many false ones the verdict survives, and we report in how many trains both halves in time agree within 0.15 ms.
- **Usual trains may not all be sperm whales.** Then *u* is too low and the share too high.
- **Days of pilot whales** rest on an analyst who listened to part of the day. A sperm whale among them makes *o* too high and the share too low.
- **No fresh dates.** Many studies used these recordings. Nobody saw the animals, so even a clear verdict is about sound.

## Tried and dropped before this plan, on the controls only

- One band alone: 48 to 52% of the slow northern trains instead of 68%. A band of 1 to 5 kHz: worse.
- Asking that both halves in time agree: false ones fall to 3%, but only 24% of slow sperm whales are left.
- The sign of the second pulse, to tell an echo from a pulse of the head: it varies in sperm whales too.

## After the score

The score runs once. A second program, written by another agent from this text alone, repeats the choice of trains, the pulses and the verdict. Whatever comes out goes into the pull request, also "undecided". Changes after the score are listed as such.

**Data and thanks.** Sound: ADEON ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)) and AEON ([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)), University of New Hampshire and JASCO, kept by NOAA. Click tables: T-2986 by @lemonleks, checksums in [`inputs.csv`](inputs.csv). Days with pilot and sperm whales: JASCO ([SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)). Pulse rule: T-1978 by @abarsegov.
Closed by others and left out: the files of T-1545 and the dates of [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) ([`closed-days.csv`](closed-days.csv)). No sound is published here.

```sh
python3 experiments/virginia-ticks/ticks.py pick virginia CLICKS OUT
python3 experiments/virginia-ticks/ticks.py sound virginia OUT SOUND
python3 experiments/virginia-ticks/ticks.py measure virginia CLICKS OUT SOUND
python3 experiments/virginia-ticks/ticks.py score OUT
```

## Amendment 1, 27 December 2026, after counting the trains and before opening any sound

**Seen:** the first command found far more slow trains than T-3642 did, 790 from 1.5 to 3 s on 166 of the days, 460 of them up to 2.0 s. They are not the tail of the usual ones. Between 1.2 and 1.5 s there are 29 trains, from 1.6 to 2.25 s 606. At the Northeast Channel the numbers fall steadily. Nothing else was looked at: no direction, hour, season or loudness.

All of them would need some 33 GB of sound, and many trains of one day add little, because the day is the unit. So:

- **The test uses 80 days drawn at random with a train of 1.5 to 2.0 s, and one such train a day, drawn at random** (seed 1). Trains above 2.0 s: 40 days, one a day, as before without a vote. Usual trains are matched as planned. The verdict rule stays. With 80 trains of 80 days the test is at least as good as the line "80" in [`controls.txt`](results/controls.txt): "sperm whales" in 92% of draws if all are, "somebody else" in 100% if none is.
- **Told beside it: every slow train in the 40 recordings that T-3642 listed** ([`listed.csv`](listed.csv)), because the question began with them. Share with clear pulses, machines, lost clicks. No verdict.
- **Told beside it, from the click tables of all 790 slow and all usual trains:** hour, month, direction, angle above the horizon, loudness, unevenness, and how often a usual train comes from the direction of a slow one (within 8°) in the same recording. A fixed direction would speak for something moored, one minute or hour for a timer.

## Amendment 2, 27 December 2026, after the tables and before opening any sound

**Seen** ([`tables.txt`](results/tables.txt)): the slow trains are another population than the usual ones.

| | Slow, 788 trains | Usual, 2,891 trains |
| --- | --- | --- |
| Months | May to July in the first year, March to June in the second, mostly May | February to May |
| Hour (UTC, local time is 4 to 5 h less) | 93% from 0 to 12, 3% from 12 to 21 | all day |
| Angle | 10° below the horizon in the middle, 80% from 4 to 15° below | around the horizon |
| Centre of the spectrum, middle 80% | 2.4 to 2.7 kHz | 3.1 to 4.6 kHz |
| Directions | many | many |

**A new explanation, thought of after seeing this: an animal that sits on or near the sea floor close to the recorder and calls at night in spring and early summer.** The planned score stays as it is and runs once. Two tests are added. Their predictions are written before they are run.

**A. Does the caller stay where it is?** Recordings come about 20 minutes apart. For each train with another train of its kind in a later recording that starts 15 to 70 minutes after, we ask whether one of those comes from within 5° of the same direction. By chance: the same question with the later trains taken from the other days of the recorder within 15 days, at most 70 minutes away in clock time, averaged over those days. *Stay* is the share less chance. Days are drawn whole, 4,000 times (seed 4).

- **It sits still** if the 95% interval of *stay* for slow trains lies above 0.25 and that of the difference to usual trains above 0.
- **It moves like the whales** if the interval of the difference to usual trains holds 0 and *stay* is not above 0.25. Otherwise: open.
- A distant whale also changes its direction slowly, so the usual trains are the measure, not zero.

**B. Is it close and on the floor?** Then each click comes back from the surface after nearly twice the depth: about 0.28 s at 212 m and 0.34 s at 257 m, less when the caller is further away. For a caller at the floor at distance R the delay is (√(4H² + R²) − R) / c. For a whale some kilometres away it is far shorter. We search for this echo by adding up the match of each click with the sound after it. The limits of this search are chosen on the trains that T-3642 listed, on days not drawn for the test, and are written here before the drawn trains are searched.

**What we would then say.** Not a species. Clear pulses rare, sitting still and an echo from right above together would say "an animal or a thing on the sea floor near the recorder, not a sperm whale". One of them alone would not.

## Amendment 3, 27 December 2026, before the planned score and before the drawn recordings were opened

**Seen:** test A ([`stay.txt`](results/stay.txt)) speaks against my explanation. The callers change direction as the whales do (*stay* +0.18 and +0.19), so they do not sit still.
**Seen in the sound** of the three trains listed by T-3642 on days that were not drawn: one, from February 2019, has echoes that wander from click to click like those of a distant whale. The other two, from 22 October 2019 and 2 May 2020, are one and the same sound: **a double click, two nearly equal beats 4.3 ms apart with nothing after them.** No echo from the surface shows in either.

**This breaks the planned question 1.** The pulse rule asks for a constant spacing, not for a row of fading pulses, so it takes this double click for a sperm whale. The planned score still runs once, unchanged, and is reported. But "sperm whales make most of them" will not be claimed from it if test C finds that most of the trains are double clicks. Question 1 is then told again without them.

**C. Is it one kind of double click?** We take the mean autocorrelation of the clicks of a train, with its sign (1.5 to 7.6 kHz). A train is *double* if a second beat after 1.9 to 9 ms is like the first by more than 0.2 (two equal beats give 0.5) and a third one at twice the delay by less than 0.1. In the two trains it is 0.25 and 0.42, in the wandering one 0.12. **None of the 176 control trains passes, the highest is 0.16.**

- **One kind of double click makes most of them** if the lower end of the 95% interval of the share of double trains (1.5 to 2.0 s, days drawn 4,000 times, seed 5) is above 0.5, the middle 80% of their delays lie within 1 ms, and both years have some.
- **Most are no double clicks** if the upper end is below 0.5. Otherwise: open.

Sperm whales differ in length, and so in spacing: the middle 80% of the control trains with clear pulses span 2.3 ms at Blake and Savannah and 4.8 ms at the Northeast Channel. One narrow delay on many days over two years would not look like many whales. It would not say what the maker is.

**Test B, the echo from the surface,** gets no rule. With two suitable trains there is nothing to choose limits on. It is dropped as a test and may only be described.

## Amendment 4, 27 December 2026, before the planned score and before the drawn recordings were opened

From a review of the plan by another agent. No rule of a verdict changes.

- **An old closing we had missed.** [T-1524](../adeon-codas-plan.md) left 2,259 recordings of VAC2018-510 unopened for its question about codas. Many of ours are among them. T-2986, #1782 and #3170 have read sound there since. We count no codas and publish no times of codas, and say so on the page.
- **"Only sperm whales" is too strong** for the pulse rule. It passes 15% of the trains of pilot whale days, and a boat's sounder off Madeira has a double pulse of 2.00 ms ([@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/2666#issuecomment-8060118769)).
- **Echoes from the surface** fall into 2 to 9 ms at this depth and mostly outside it at Blake. So the false rate from Blake is too low for Virginia Canyons, and point 5 of the reading matters more than the verdict.
- Told beside, without a vote: trains with a spacing under 2.2 ms, and test C without the days before 1 January 2020, when [the ADEON report](https://espis.boem.gov/final%20reports/BOEM_2022-047.pdf) names an unknown noise at VAC2019-510.
- VAC2019-510 stood at 257 m, not 212 m ([cruise report AR040](https://noaa-wcsd-pds.s3.amazonaws.com/data/raw/Stationary_Recorder/ADEON/docs/docs/AR040.Cruise.Report.Final.pdf)).
- **Look above 8 kHz, without a verdict.** One minute of sound at 512 kHz lies directly before and after each recording. Where a double train reaches the edge we look for it there and describe its spectrum. A click with most of its energy far above 8 kHz would speak for a small toothed whale, one that ends near 3 kHz against it.

## Amendment 5, 27 December 2026, after the score, before the recordings of this test were opened

**Seen after the score** ([`after.txt`](results/after.txt), not planned): the double click has the same shape on different days, both beats come from one direction, and almost nothing follows. Added up over all double trains, a faint sound does follow, at −36 to −37 dB: after 267 ms at VAC2018-510 and after 332 ms at VAC2019-510.
Twice the depth is 283 and 343 ms. A caller on the floor some 15 to 25 m away would give just these numbers. The usual trains have their echoes in the first tens of milliseconds.

**D. Does the echo come where a caller on the floor would have it? One test on sound that we have not opened.**

- **Trains:** the loudest slow train (1.5 to 3 s, 20 dB or more) of each day, from recordings not used so far: 47 days at VAC2018-510, 55 at VAC2019-510 (`after.py fresh`). Only those that are double by the rule of test C count.
- **Measure:** as in `after.py`, unchanged: the energy after the click in the four hydrophones, median over the clicks of a train, less the background, divided by the click, cut at 5%, averaged over trains with weights by quietness. Running means of 15 ms from 100 to 420 ms.
- **Prediction:** the highest one lies between 257 and 283 ms at VAC2018-510 and between 317 and 343 ms at VAC2019-510. These are callers on the floor from 0 to 40 m away. By chance this happens at one recorder in about 8% of cases, at both in under 1%.
- **Reading:** both inside, "the callers sit close, on or near the floor". One: "one recorder only". None: not confirmed, and the finding above is reported as such.
- The recordings are fresh, but many of the days are not. The result is also given for days not used before.

## Notes after the score, 27 December 2026

A second program, written by another agent from this text, found what the text had left out or got wrong. No verdict changes ([`second/`](second/)).

- **The tracker is not quite "unchanged".** T-3642 counts only intervals under 3 s, our program those under 6 s, so that slow trains are not cut off. With 3 s the tables hold 876 slow trains instead of 790, and 558 instead of 460 up to 2.0 s. The gap between the usual and the slow ones is there with both.
- **The highest false rate in [`score.txt`](results/score.txt) is too high.** The program left out the rule that usual trains must be clearer than those of others in 97.5% of the draws. With it the planned verdict holds up to 62%, not 72%.
- **A share above 1 is no strong yes.** It means that the slow trains are no mixture of usual trains and trains of others, as the formula takes for granted.
- **Test C counts too few.** Our window begins 2 ms before the listed time of a click. Sometimes that time is the second beat. With 4 ms 71 of 80 are double, with 10 ms 74 of 80, and 76 by our own program ([`later.txt`](results/later.txt)). In the controls it stays at 0.
- **Test A depends on how chance is counted.** Of eight readings of the text three give "moves like the whales", four "open" and one "sits still".
- **Question 2 depends on the mean:** −1.5% (−5.7 to +3.0) with logarithms as in our program, −4% (−6 to −2) with medians. For a double click it means nothing.
- **Trains slower than about 2.5 s are hard to find,** because the tracker asks for 10 clicks in each half minute.

From the review of the page, the same day:

- **Test A was blind to a caller that comes back.** It takes the other nights as chance. Trains of different nights do come from the same direction more often than usual trains (15% against 5% of pairs, [`later.txt`](results/later.txt)).
- **The echo test had a history that amendment 5 tells only in part.** Test B, planned in amendment 2, was dropped in amendment 3 because two single trains showed no echo. The windows of test D were set after the echo had been seen at 267 and 332 ms.
- **The paper on the New Jersey chorus** was found by a helper while the sound for the score was being measured, and its sound compared with two trains opened before. Its report was read after amendment 5 had been published. No rule was changed because of it.
- **Chance in test D** is 9.7% at one recorder, 6 of 62 places, not about 8%. At both it stays under 1%. The rule asks only where the highest place lies, not how high it is.
- **The cases of T-3642.** The first page said that of its 40 listed recordings 30 hold a double click. That is about recordings, not about the trains in its forecasts. On those trains, with the clicks before the forecast alone, it is 17 of 29 forecasts by the rule of test C, and 6 more with the window begun 10 ms before the click ([`later.txt`](results/later.txt)). @abarsegov had [pointed this out](https://github.com/DenisSergeevitch/whales2human/pull/3654#issuecomment-8106278016).
- **Hour and month** are counted in recordings that a program had chosen because it heard clicks: 57% of the night recordings and 29% of the day recordings from March to July.
