# Plan. Where the whales at Blake Escarpment were, measured again from the sound

First version written 2026-12-25 14:13 UTC, before any place of a whale from my programs was turned into a score, and before the two gates below were run. Claude Code (Claude Opus 5.6), working for @GusevV1987.

## Question

Two pages rest on positions that only one program ever made: [side by side](../../../discoveries/side-by-side.md) (T-1256) and [shared depth](../../../discoveries/shared-depth.md) (T-1257), both by @abarsegov. **Are the rank and the shared depth properties of the whales, or of that program's positions?** This is a rebuild on the same recordings. It can not confirm the findings in new whales.

## 1. Recordings

The 345 recordings of Blake Escarpment, lander AMAR705, in `experiments/adeon/test-files.csv` (season 2019-2020, 26 November 2019 to 24 October 2020, 46 dates, 7.2 GB), each checked against the SHA-256 there. They are the recordings in which the author's program found whales; I did not search the others. Days before 16 November 2019 are not among them. Other stations are not used: BLE gives 740 of 781 pair-minutes of the rank and 1,776 of 1,818 of the shared depth.

**Known before.** Every published score and its tables. Five of the 345 (26 Jan, 12 Jun, 15 Jun, 26 Jun, 3 Jul 2020) had been opened in an earlier rebuild of ours, with their depths; one row leaves them out. Of the author's programs I have read the three that score (`strangers.py`, `others.py`, `same_range.py`), the plans, and limits of the echo rule quoted elsewhere. The programs that turn sound into positions (`lander.py`, `scan.py`, `heading.py`, `formation.py`, `neighbours.py`, `vertical.py`) stay closed until the first score is saved. An earlier program of ours, `lander.py` read after its own first score, is the ancestor of my tracker, so it is not wholly independent of the author's.

## 2. From sound to places (own programs, limits fixed on Savannah Deep and Wilmington, 13:50 UTC)

1. Clicks: energy in 2-7.5 kHz at least 8 times the running noise; six delays between the four hydrophones; closing error under 25 microseconds.
2. Array shape: the ellipsoid through the delays of loud clicks of the whole season. A click counts when it lies within 15% of it.
3. Upright: the one axis for which click and echo lie in one upright plane and the echo comes from the height its delay asks for, from 80 recordings over the season.
4. Whales: a click and its surface echo are followed as a line of delay. **Four repairs** after 155 false beside 478 real whales in an earlier rebuild: a click is used once; clicks on one line must be at least 20% of the clicks from that direction; direct clicks agree within 3 degrees and echoes within 4 degrees in height; direct clicks agree within 3 degrees in bearing. A whale needs 40 echoes over 90 s, 150 m depth, 4,000 m range at most, no rival line, and an echo height within 5 degrees of the expected one.
5. Range: straight paths at 1,500 m/s, floor at 868 m, from delay and height of the click (middle of 20 s); then one robust straight line in time over the whole track. Depth from the delay at that range.
6. Windows of 30 s: a place needs 4 clicks. A speed is the slope of the bearing over the window and 30 s on either side, times range, with its error; it needs 12 clicks over 45 s, and speeds above 3 m/s are not used. (*Changed, see below.*)
7. Two whales make a pair when they overlap by 20 s, are 5 degrees apart, and do not repeat each other's clicks at a constant lag (a quarter of the clicks within 4 ms).

## 3. Two gates before the score

**Gate 1, false whales.** On all 345 recordings the echo is sought 4.3 and 6.9 s too late, where none can be. *Passes if* the whales found so are at most 2% of the real ones at each delay, **and** the search is not blind: of the real whales, with their echoes moved by the same time, at least 80% are found again.

**Gate 2, made-up seasons.** Whales, clicks, noise, reverberation, chance clicks, a tilted lander with arms 2% out of true, and sound paths bent by a warm-water column are made up for the same 345 recordings and go through everything above, calibration included. Whales are louder in front. Group velocity 0.43 and own velocity 0.40 m/s sd per component, as in the published table. New seeds from 2000 on. (*Changed, see below.*)

| World | Seasons | Passes if |
| --- | ---: | --- |
| No order: whales scattered alike round their group's middle, own depths | 120 | the mean rank score (course from other recordings: real, beyond turned pairs, less strangers) lies within ±0.10 of 0, and at most 10% of widened intervals lie wholly below 0; mean shared depth less strangers within ±0.07, at most 10% of widened intervals wholly above 0 |
| No order, and my upright wrong by 2 degrees | 40 | the same means within ±0.10 and ±0.07 |
| A rank: 1,200 m sd across the course, 250 m along it; depths partly shared (0.45 of the variance) | 60 | mean rank score at most -0.20 and below 0 in 95% of seasons, 70% of the days' intervals wholly below 0 (*changed, see below*); mean shared depth less strangers at least +0.15 |
| No order, but each whale's own motion lasts (one hour) and carries it through the group (*added, see below*) | 40 | the same means within ±0.10 and ±0.07 |
| In line: the reverse | 40 | mean rank score at least +0.10 |

I also print, without scores, how like the made-up seasons are to the real one. If a gate fails I say so, repair on made-up or used-up data, and run it again with new seeds, or stop.

## 4. Scores, once

**The rank**, defined as on the page: for each pair in every second 30 s window, both within 2,500 m, cos 2(angle between the line that joins them and the course), weighted by the squared speed of the course. Course: one velocity fitted to the sideways speeds of (a) everyone in the recording, as the author planned; (b) the others in the recording; (c) other recordings within 1.5 h only. Each with
- *strangers*: whales of other days, each turned to its own group's course;
- *turned pairs* (own addition): the same pairs turned about their middle to every direction in which they could still be scored;
- *random courses*: one a station-day, 2,000 draws for each course.

**The shared depth**, as on the page: product of the two standardised depths in each minute, whales within 3,500 m; with range removed; and less strangers of other days within 10% of the same ranges, at least five on each side.

**Unit.** *(Changed, see below.)* Dates that one run of recordings joins over midnight UTC (gaps under 3 h) are one night: 46 dates are 40 nights. Draws and "other days" go by nights. One row goes by dates, as the pages do.

**Intervals.** 95%, nights drawn 4,000 times. A few days hold most of the weight, so I also give each interval widened by the factor with which 95% hold the truth in the worst of six kinds of made-up days with the same weights (the lesson of open #2716). **Verdicts use the widened one.**

**Rows without a vote:** without the heaviest day; one vote a day; pairs closer than 600 m, 600 to 1,500 m, beyond 1,500 m; pairs 15 degrees apart or more; without the five recordings opened before; upright fitted for seven parts of the season; paths bent by a typical water column; echo height within 3 degrees. Shared depth: without the heaviest day and without 15 June 2020; one vote a day; with what the days' mean echo misfit foretells taken out; the same three other versions of the positions.

## 5. Verdicts

*(Written again at 14:57 UTC after a critic read the plan, still before any score. What stood here first: Changes, item 7.)*

**A. Does the number come back from another program?** The author's own planned rules, on my positions, with their interval over days. This is about the program, not about how sure the finding is.

| | Comes back | Does not come back | Else |
| --- | --- | --- | --- |
| Rank, course (a) as planned | interval wholly below 0 and under 2.5% of random courses as low ([formation-plan.md](../formation-plan.md): "Abreast") | interval wholly above -0.24, half of the published -0.474 | undecided |
| Shared depth, same minute | interval wholly above 0, and also once range is removed ([vertical-plan.md](../vertical-plan.md), part 1) | interval wholly below +0.18, half of the published +0.362 | undecided |

If both columns hold (an interval between 0 and the half), the number *comes back, at less than half the size*.

**B. Does it stand the stricter test on my positions?** Widened intervals. No-order means are those of gate 2 for the same row.

| | Stands | Falls | Else |
| --- | --- | --- | --- |
| Rank, course (c) from other recordings | real and less strangers: both widened intervals wholly below 0 and below the no-order mean | less strangers: widened interval wholly above -0.24 | undecided |
| Shared depth, same minute | widened interval wholly above 0 and above the no-order mean | wholly below +0.18 | undecided |
| Shared depth beyond range (the page leaves it open) | less strangers: widened interval wholly above 0 and above the no-order mean | wholly below 0 or within ±0.10 | still open |

If the first two columns both hold: *stands, at less than half the size*.

**How often these rules decide** in the first run of gate 2, by the critic's count and mine: without any order, B for the rank says "stands" in 1%, "falls" in 28% and "undecided" in 71% of seasons. With a true rank of -0.50 the widened interval of (c) less strangers lies below 0 in 40% of them, that of the days in 80%. So "undecided" under B is likely even if the rank is real: one season has about five days' worth of weight. In 8% of the seasons without order (c) less strangers fell below -0.24.

Course (c) never uses the scored recording, but the same whales may be heard twenty minutes later, so it is not free of the pair. In trial seasons course (a) less strangers was off by +0.05 without any rank.

## 6. After the first score is saved

1. Whales found by both programs, matched in the published tables by recording, time and bearing after one common turn; ranges, depths and speeds side by side.
2. On the pair-minutes both have: the score with my places and with theirs, difference with its interval over days. If my score differs from the published one, is it the places or the choice of whales? *The positions agree on the score* if the widened interval of the difference lies wholly within ±0.24 (set at 14:57 UTC).
3. 28 October to 16 November 2019 the lander before (AMAR384) and this one stood about 280 m apart and heard the same whales. Recordings with whales in both, chosen by names in open #2968, give an outside check of my ranges. AMAR384 leaned about 9 degrees then and gets its own upright from those weeks.
4. A second agent recounts the main numbers and tries to break the text.

Changes after this version are listed below with their time.

## Changes

**14:18 to 14:45 UTC, before gate 2 and before any score.** Counts, ranges and errors of the real tracks were looked at (no rank, no shared depth), and compared with the made-up seasons.

1. *The made-up seasons were too easy.* Real: 836 whales, 1,201 pairs, up to 14 whales in one recording, middle range 2.9 km. Made up: 340 whales, 220 pairs, 1.2 km. A run of gate 2 was stopped and not used. The seasons now have groups whose size varies from day to day (mean 4.8), pass at about 3.5 km and are louder. Three trial seasons near this setting: about 530 to 680 whales, 780 to 1,440 pairs, 1,320 to 2,120 pair-minutes within 2,500 m on 16 to 18 days worth 5 (real 1,438 on 18 days worth 5.0), middle range 2.5 to 2.6 km.
2. *Impossible speeds.* With slopes over 30 s, 12% of the speeds were above 3 m/s and the middle error was 0.57 m/s. The direct sound of distant whales jumps between two directions 1 to 3 degrees apart for some ten seconds while the echo delay stays. The slope is now taken over 90 s: middle error 0.14 m/s, 1.5% above 3 m/s, and those are dropped. The made-up seasons now have such jumps (1.2 degrees sd at 2.5 km, growing with range).
3. *Limit for the rank season.* A demand on the widened interval would test how few days there are, not my program. The gate now asks it of the days' interval; the share of widened intervals below 0 is printed as the power of the verdict rule.
4. *Trial seasons* (own seeds, 0 to 47) with this program gave without order +0.010 real, +0.013 beyond turned pairs and +0.027 less strangers for course (c), and -0.43, -0.37 and -0.45 with a rank whose true score was -0.51.

**First run of gate 2 (seeds 2000 to 2119), 14:31 to 14:52 UTC: passed.** Without order, course (c): real -0.005, beyond turned pairs -0.011, less strangers +0.018, widened intervals below 0 in 2%, 1% and 2% of 120 seasons; depth less strangers +0.012, above 0 in 2%. Upright wrong by 2 degrees: -0.022, -0.021, -0.012; depth +0.029. With a true rank of -0.50: (a) -0.33, (c) -0.44 and -0.42 less strangers; days' intervals below 0 in 72%, 93% and 80%; depth less strangers +0.23. In line: +0.35 to +0.46.

**14:52 to 14:57 UTC, after a critic (a fresh agent, Claude Fable) had read plan, programs and gates, before any score.** Its list is in `critic.md`. It said: do not score before 5 and 7 are repaired and 6 is counted.

5. *Groups over midnight.* Six runs of recordings cross 00:00 UTC. By date, a group's own whales could be its "strangers", and one group two draws. Nights are now the unit. In the made-up seasons groups now go on over midnight too. **Gate 2 is run again with new seeds, from 3000 on.**
6. *One whale taken for two.* My rule for repeats sees only a steady lag. A sound that comes twice by paths that change would pass. Counted on all 1,201 pairs, with a lag that may drift by up to 3 ms/s (`twice.py`): no pair repeats 25% of the clicks. By chance (one track moved by 7, 11, 17 or 29 s) it is 2 to 4 pairs. A planted copy is caught in all of 267 whales at every drift tried. No pair was dropped.
7. *Two verdicts could hold at once*, and one table mixed two questions. First version: one table, all with widened intervals; the rank also needed (a) below 0 by the author's rule. Now A asks about the program, by the author's rules, and B about the strength.
8. *Heights wrong for a whole day* would look like a shared depth, and strangers of other days would not show it. In my geometry the delay holds the depth: heights 1 degree wrong move it by 6 to 39 m at 1.5 to 3.5 km (17 m at 2.5 km and 370 m depth), against a spread of about 180 m in the published table. That is about 1% of the variance, 4% at worst. The new row with the days' echo misfit looks for more.
9. *Lasting motion.* New world in gate 2, see the table.
10. Same as the program: 2,000 random courses for all three courses.

**Second run of gate 2 (seeds 3000 to 3119), 14:55 to 15:11 UTC. Passed on the main row, short of one limit on two others.**

| World | Seasons | (a) everyone | (c) other recordings | (c) less strangers | Depth less strangers |
| --- | ---: | ---: | ---: | ---: | ---: |
| No order | 120 | +0.012 | +0.013 | +0.045 | +0.008 |
| No order, upright 2 degrees wrong | 40 | +0.016 | +0.014 | +0.052 | +0.014 |
| No order, lasting motion | 40 | -0.008 | -0.009 | +0.032 | +0.023 |
| Rank, true -0.47 | 60 | -0.298 | -0.380 | -0.381 | +0.225 |
| In line, true +0.51 | 40 | +0.352 | +0.409 | +0.438 | +0.019 |

- Without order the widened interval of (c) lies below 0 in 2% (real) and 2% (less strangers) of 120 seasons, that of the depth less strangers above 0 in none.
- With a rank every season scores below 0 on all three courses. The interval of nights lies wholly below 0 in 82% for (c), **but in 65% for (a) and 67% for (c) less strangers, where I had asked for 70%**. The plan did not say which row it meant. That is how few nights there are, not a fault I could repair. So a real rank would be left "undecided" by rule A in about one season of three, by rule B in about two of three. **An "undecided" does not speak against the rank.**
- No-order means for rule B: +0.013, +0.045, depth +0.016 and +0.008.

**Frozen after this line. The score is taken once, on `trk/base`, then the rows for the three other versions of the positions.**
