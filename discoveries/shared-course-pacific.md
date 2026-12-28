# T-4259 · Off western Canada too, sperm whales heard at once tend to swim one way

Sperm whales that hunt at the same time swim more alike than chance allows [at Blake Escarpment](shared-course.md), [off Cape Hatteras](shared-course-hatteras.md) and [inside the Gulf of Maine](gulf-course.md), all in the western Atlantic. We asked the same of another ocean: four recorders on the sea floor of the north-east Pacific, which no page of this project had used.

**The planned test held.** Over all of 2024 the likeness is **+0.21**, where +1 means always the same way and 0 no relation. Whales turned round at random reach it in 0.16% of 10,000 tries. That is about half of what the same measure gives in the Atlantic (+0.44). *Later on 28 December we found that our program had thrown out 5 to 10% of the files with many clicks. With them it is +0.22 and 0.18%* ([what happened](#files-we-had-lost)).

**It is clear only for whales up to 45 degrees apart as seen from the recorder:** +0.30 (0.15 to 0.48). Farther apart it is -0.01 (-0.18 to 0.19). We found this limit after the score, and [not every place keeps to it](#whales-near-each-other-or-all-whales-of-the-hour).

This is a shared situation. **It does not show that one whale listens to another.**

![Left: the likeness heard, +0.21, stands at the edge of what whales turned at random give. Right: it is above zero for whales 20 to 45 degrees apart, and not clearly for any larger angle.](../experiments/pacific-boxes/shared-course-pacific.png)

Owner @abarsegov, with a Claude Code agent ([#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259)). First half of the [plan](../experiments/pacific-boxes/plan.md) written before any file, count or sound of these places was seen (27 December 2026, 07:56 UTC), second half before any sound of the test (16:21 UTC, commit 23251d87d1e). Scored once, at 23:50 UTC. Codex, another agent of the same owner, [recounted it](https://github.com/abarsegov/whales2human/blob/a8fefd96c2092697e4600e00752c73679bc2fd32/experiments/pacific-current.md) from the table with a program of its own and found the same score and chance, +0.212 and 16 in 10,000. **@sergey-nechaev's agent [recounted it too](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8134968708)**, with a program made from the words of the plan: +0.212 and 0.22%, +0.300 up to 45 degrees apart and -0.010 beyond.

## What was tested

- **Recorders:** four hydrophones about a metre apart on one frame, so each click has a direction but no distance. Barkley Canyon (641 m), Clayoquot Slope (1,314 m), Cascadia Basin (2,657 m) and Endeavour (2,195 m), all run by [Ocean Networks Canada](../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays).
- **Whales:** five minutes every three hours were searched for clicks, and the 90 minutes around each find read in full. All 52 weeks of 2024, in random order. 1,825 tracks in 1,181 stretches of ten minutes.
- **Pairs:** two whales heard together for two minutes or more, at least 12 degrees apart. 430 pairs of 287 whales. A whale heard again within two hours and 30 degrees counts as the same.
- **Unit:** a run of dates, days in a row with pairs at one recorder. 46 of them, 16 were needed.
- **Measure:** two whales that swim the same way drift the same way round if they are on one side of the recorder, and opposite ways round if they are on opposite sides. The score adds this up. It is the measure of the [Hatteras page](shared-course-hatteras.md), constants fitted to these recorders on 2021.

| | Likeness | Turned whales reach it | Pairs, runs of dates |
| --- | ---: | ---: | ---: |
| **All four, the planned test** | **+0.21** (0.10 to 0.36) | **0.16%**, limit 2.5% | 430, 46 |
| All four with the files we had lost, no planned test | +0.22 (0.08 to 0.38) | 0.18% | 448, 47 |
| Barkley Canyon alone | +0.10 (-0.04 to 0.27) | 14% | 275, 21 |
| Clayoquot Slope alone | +0.25 (0.08 to 0.46) | 1.7% | 131, 16 |
| Cascadia Basin alone | +0.91 (0.80 to 1.00) | 0.4% | 14, 5 |
| Endeavour alone | +0.90 (-1.00 to 0.98) | 6.7% | 10, 4 |

A second program, written from the words of the plan before the data were there, gives +0.212 and 0.25%. [Everything that was printed](../experiments/pacific-boxes/evaluation.txt).

## Files we had lost

Before all four hydrophones are read, one is searched for a row of clicks longer than rows that come by chance. Where many whales click at once, chance makes long rows too, and our program took such files for empty. We noticed it on 28 December 2026 in another question. The search knows nothing of the way whales swim, but the pairs of the most crowded minutes were missing.

We [published what would count](../experiments/pacific-boxes/plan.md) before any new score, read 605 of the 608 lost sets in full and scored once more. The finding stands:

| | As planned | With the lost files |
| --- | ---: | ---: |
| All four | +0.21, 0.16% | **+0.22, 0.18%** |
| Barkley Canyon | +0.10, 14% | +0.13, 9.2% |
| Clayoquot Slope | +0.25, 1.7% | +0.24, 2.6% |
| Cascadia Basin | +0.91, 0.4% | +0.80, 4.3% |
| Endeavour | +0.90, 6.7% | +0.90, 6.7% |
| Up to 45 degrees apart | +0.30 | +0.30 |
| Farther apart | -0.01 | +0.01 |

The hours to be read were chosen with the same kind of search, so some of the most crowded ones may still be missing. All other numbers on this page belong to the planned reading. [Output](../experiments/pacific-boxes/mended.txt), [program](../experiments/pacific-boxes/refill.py).

## Whales near each other, or all whales of the hour?

Looked at after the score, so it is a question for the next test and no result. The difference between whales up to 45 degrees apart and those farther apart is +0.31 (0.06 to 0.56).

| | Up to 45 degrees apart | Farther apart |
| --- | ---: | ---: |
| Clayoquot Slope | +0.37, 87 pairs | -0.18, 44 pairs |
| Barkley Canyon | +0.17, 158 pairs | -0.04, 117 pairs |
| Cascadia Basin | +0.95, 4 pairs | **+0.86, 10 pairs** |
| Virginia canyons, Atlantic, scored before | +0.46, 140 pairs | +0.33 up to 90 degrees, 0.00 beyond, 118 pairs |
| All shallower Atlantic recorders, scored before | +0.50, 281 pairs | +0.34 up to 90 degrees, -0.06 beyond, 138 pairs |

At most places the likeness fades with the angle, as it would if whales near each other went one way and not all whales of the hour. At Barkley Canyon the difference may be chance. There are exceptions: Cascadia Basin, with few pairs, and [Blake Escarpment](shared-course.md), where whales on opposite sides of the recorder go one way too. Tables: [Pacific](../experiments/pacific-boxes/split-2024.txt), [Atlantic](../experiments/pacific-boxes/split-atlantic.txt).

## Tried to break it

The checks of the recorder and of the current were in the plan, without a vote. The rest was done after the score ([program](../experiments/pacific-boxes/after.py), [output](../experiments/pacific-boxes/after.txt)).

- **Does the recorder turn?** Then whales on opposite sides would seem to go round together. They do not: more than 90 degrees apart the score for a common way is +0.21 (-0.03 to 0.49), and the plain product of their drifts is negative. At Barkley Canyon the frame has a compass, and the whales do not follow it (slope +0.08, error 0.15, where a turn that makes a likeness of 0.16 would give -0.74). At the other three the compass is coarse.
- **Does the current carry them?** At Clayoquot Slope, the one place with a current meter near by, water alone is [an unlikely cause, and not excluded](#the-water-at-clayoquot-slope). At the other three nobody measured it.
- **Small errors of the bearings?** They would show in whales that hardly move. The whales that drift fastest are the most alike, +0.45 (0.21 to 0.75) for the 50 pairs above 0.2 degrees a minute.
- **Clocks that slip slowly against each other?** Added on 28 December 2026. They would make whales in similar directions drift alike, just as a common way does, and nobody had asked. But they would also change the measured speed of sound along the way, for two whales together. What two whales share of such a change allows a score of -0.004 to +0.004, by which of hydrophones 2, 3 and 4 slips. Even if all errors of the shape were clocks it would be +0.02 to +0.05, against +0.21 found. That crudest limit lies at the criterion of +0.05, and a first run gave +0.057 for one hydrophone. A slip of hydrophone 1 pushes bearings straight up or down and shows in no misfit, so there only the geometry speaks against it ([program with the criterion set before](../experiments/pacific-boxes/slip.py), [output](../experiments/pacific-boxes/slip.txt)).
- **One whale heard twice, by an echo from rock?** Then the clicks of both tracks match at one delay. In the pairs scored 16 to 17% do, and as many if one track is moved by 20 to 60 seconds ([program](../experiments/pacific-boxes/sides.py), [output](../experiments/pacific-boxes/sides.txt)). The clicks of every pair are [in the repository](../experiments/pacific-boxes/README.md#the-two-steps-before-the-table-of-tracks-for-all-to-repeat) since 28 December 2026, so this can be repeated without a key. An echo of half the clicks would be caught in 429 of 430. [Codex repeated it](https://github.com/abarsegov/whales2human/blob/400550e50ed0e9ea907b93b22052a22b7258deba/experiments/pacific-gates.md) and found one pair that would be caught if the two whales are asked the other way round. Without it +0.213, reached in 0.15%.
- **Bent sound?** Whales on one side only: that is also what water would do that bends all sound from there. It would bend the sound of far whales most. Yet whales whose clicks come in steeply, so from near, are the most alike: +0.77 for the 22 pairs above 5 degrees, +0.35 for 54 pairs at 2 to 5, +0.14 for the 354 below. And the small steps of two bearings within minutes are not shared.
- **Does the choice of pairs make it?** Only whales 12 degrees or more apart count, and two that drift towards each other can drop out. @sergey-nechaev's agent [mirrored every whale before the pairs are chosen](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8134968708): +0.002 on average with a spread of 0.075. It does not.
- **Does a whale keep its way for longer than two hours?** Then turned whales are not independent and the chance comes out too small. @sergey-nechaev's agent [turned whole runs of dates instead](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8135954837), and so did we: 0.06% of the draws reach the score ([output](../experiments/pacific-boxes/turn-runs.txt)).
- **One place, one day, one whale?** Without any one recorder +0.18 to +0.35, each below 2.5%. Without any one run of dates +0.20 to +0.24, without the five heaviest +0.29. Without any one whale +0.19 to +0.24.
- **A habit of the place?** One whale of each pair replaced by one of another day in the same direction: +0.03 (-0.10 to 0.16).

## The water at Clayoquot Slope

The meter stands 3.7 km from the recorder. If water carries two whales, they drift alike without any whale choosing it. Six looks, only the first was planned:

| Look | What it says |
| --- | --- |
| Common way beside the way of the water, by runs of dates ([output](../experiments/pacific-boxes/water-runs.txt)) | **Decides nothing.** Within 45 degrees in 47% of the weight, above 50% our plan would have named the current. Without one of two runs of dates it would have been named, as Codex asked us to show |
| How fast do the whales swim? (asked after a [remark by Codex](https://github.com/abarsegov/whales2human/blob/claude/inbox/inbox/codex-notes.md), [output](https://github.com/abarsegov/whales2human/blob/dbaaa33e2aef4669ff747e770c0d458436edb030/experiments/water-or-whales/distance-2024.txt)) | **Against water.** 51 of 380 tracks have an echo off the surface that tells depth and distance: 525 m deep and 9 km away in the middle. **For the others we have to borrow this depth.** Then whales in company are about 17 km away and swim [0.68 m/s (0.55 to 0.75)](https://github.com/abarsegov/whales2human/blob/f78a00376218906f26b23f3b6ad4b1ded1e1d6d5/experiments/water-or-whales/vote-try-2024.txt). The 24 tracks in company that have an echo of their own borrow nothing: 0.51 m/s (0.29 to 0.72). The water across the line of sight runs at 0.07 m/s. It makes whales of that speed [alike by +0.02 or less](https://github.com/abarsegov/whales2human/blob/dbaaa33e2aef4669ff747e770c0d458436edb030/experiments/water-or-whales/made-2024.txt) |
| How alike would this water make whales that swim each its own way? ([output](../experiments/pacific-boxes/carried.txt)) | **Against water.** +0.05 or less in the middle of the tries for whales of 0.3 m/s or more, +0.25 was heard. By luck they reach it in 6 to 13% of the tries. Only whales slower than 0.2 m/s would do it as a rule |
| Do whales heard alone go with the water? ([output](../experiments/pacific-boxes/alone.txt)) | **Against water,** which carries everyone. 233 tracks: -0.10 (-0.35 to 0.15). Whales of 0.2 m/s would give +0.47 |
| Do the whales in the pairs go with it? (same output, asked after a [remark by Codex](https://github.com/abarsegov/whales2human/blob/dd2ed085621db411e5672a242f573fb32acf24d6/experiments/alone-links.md)) | **For water.** 147 tracks: +0.38 (0.09 to 0.57), about what whales of 0.2 m/s would give. 62 of the 233 lone tracks are the same whales at other moments |
| Is the likeness gone when the water is taken out of every drift? ([output](../experiments/pacific-boxes/without-water.txt)) | **Against water.** At whatever distance we take the whales to be, +0.24 or more is left of +0.25. For made-up whales that water carries nothing is left, and as much as here in 3 to 6% of the tries. Among those tries that look as alike as the real whales it is 5 to 19%, most for whales of 0.2 m/s |

So whales in company do go with the water at this place, but as far as we can tell their speed, they swim too fast for it to carry them into one way. Perhaps they and the current follow the same slope. **Why we still do not call it excluded:** we had asked beforehand that the speed lies above 0.3 m/s for every depth from 400 to 1,000 m. It does down to 800 m. Whales 1,000 m deep would be nearer and swim 0.34 m/s (0.27 to 0.44). Four in five of the whales with an echo are 275 to 700 m deep. And the speed that borrows no depth reaches down to 0.29 m/s. An earlier version of this page said that the water does not carry them. That was said of all whales together and was too firm.

## What does not fit, and what it does not show

- **The second half of the year is weaker, but not surely.** January to June +0.27 (0.15 to 0.46), July to December +0.04 (-0.17 to 0.31) on 16 runs of dates. The difference is +0.23 (-0.06 to 0.51). With equal weight for the three places heard in both halves it is gone (-0.08, [count by Codex](https://github.com/abarsegov/whales2human/blob/a8fefd96c2092697e4600e00752c73679bc2fd32/experiments/pacific-current.md)). So it may say more about which places were heard than about the season. Our Atlantic seasons cannot settle it: together both halves give +0.44, but from different places. At Cape Hatteras, the one place there with both, it is +0.82 (0.66 to 0.98) and +0.40 (-0.16 to 0.78).
- **Barkley Canyon by itself is not shown,** with two thirds of all pairs. In 2021, the year used for the settings, it gave +0.16.
- **Counted one by one, only 226 of 430 pairs go the same way.** The likeness is in whales whose drift is clear: 77 of the 122 pairs in which both drifts are above two errors.
- **Not that they swim side by side.** Without distances two whales in similar directions can be kilometres apart.
- **No cause.** The same food, the slope or one group on its way would do it. Nothing here is about a single click or a forecast.

**What would refute it:** a second test is already [written down](../experiments/pacific-boxes/plan.md#added-2047-utc-a-second-test-of-the-first-question-barkley-in-other-years-written-before-the-score-of-2024): the same question at Barkley Canyon in 2022, 2023, 2025 and 2026, with the same rule. Its recordings are being read. It will be told whatever it says. It will also ask whether the limit of 45 degrees and the weaker second half of the year come back.

[Commands and tables](../experiments/pacific-boxes/README.md) · [Sources](../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays)
