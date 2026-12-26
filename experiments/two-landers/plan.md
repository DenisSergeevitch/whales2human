# Plan: do two landers side by side confirm how far away the whales are?

By @abarsegov with a Claude Code agent. Written on 26 December 2026 at 18:01 UTC, before the arrival times or the difference of bearings had been looked at.

## Question

All our distances to whales come from echoes off the sea floor, one lander at a time. Who is near whom, who swims towards whom and who shares a depth rests on them. From 28 October to 16 November 2019 two landers, AMAR384 and AMAR705, stood close together at Blake Escarpment and heard the same whales. **Is a whale as far away as the echo says?**

That both landers give the same distance is known ([one lander moved](https://github.com/abarsegov/whales2human/blob/claude/lander-moved/experiments/adeon/lander-moved.md)) and does not answer it: both use the same formula, so both could be wrong by the same share.

## Idea

- **How far apart the landers are** follows from arrival times. A click from one side reaches one lander first, a click from the other side the other. Over all directions the difference swings by the way between them, in metres, whatever the echoes say
- **How far away a whale is** follows from bearings. The two landers see it in slightly different directions, less so the farther it is
- Together they give the scale S, the true distance over that of the echoes. S = 1 if the echoes are right

## Data

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), clicks found before, no new recording read. `table.py` finds each whale on both landers by its pattern of clicks: **235 whales in 98 pairs of recordings on 12 days, 824 windows of 30 s** ([table](table.csv.gz)). Its counts and the distances from AMAR384 were looked at, nothing else.

## Fit

`scale.py`, one fit over all windows, every whale weighs one. Unknown are the way between the landers, S, the turn of either lander, the turn of AMAR384 on 5 November, small bends of both frames (2 degrees each) and a lean of AMAR384 (1 degree). **Each pair of recordings has a clock of its own,** so nothing is assumed about the clocks. A window far off counts no more than four errors.

The interval draws days or pairs of recordings again, 1,000 times each, takes the wider and widens it 1.4 times. In made-up whales it then holds the truth in 96 to 99% of worlds.

## Rules

**Planned score, once: S.** Confirmed if the whole interval lies between 0.80 and 1.25. Wrong if it lies wholly above 1.1 or below 0.9. Undecided otherwise.

**Second: the way between the landers.** @eugeneasib finds 261 to 295 m from ships and sound ([T-3414](https://github.com/DenisSergeevitch/whales2human/pull/3414), [T-3426](https://github.com/DenisSergeevitch/whales2human/pull/3426), [T-3433](https://github.com/DenisSergeevitch/whales2human/pull/3433)), the positions in the archive say 89 m. Our interval confirms theirs if it lies between 250 and 310 m, and the archive if it lies between 60 and 120 m. It is the same sound archive and the same frames of hydrophones, so this is no independent replication.

## What the test can do

100 made-up worlds each, with whales where AMAR384 puts them and all that AMAR705 hears made up. Errors are 1.5 degrees and 8% per whale and again per window, 3 ms per arrival, plus bends and a lean that the fit does not know ([output](power.txt)).

| Landers apart | True S | S found, eight worlds in ten | Confirmed | Undecided | Wrong |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 278 m | 1.0 | 0.96 to 1.12 | 48% | 52% | 0% |
| 278 m | 0.75 | 0.73 to 0.82 | 0% | 36% | 64% |
| 278 m | 1.3 | 1.23 to 1.48 | 0% | 47% | 53% |
| 278 m | 0.9 | 0.87 to 1.00 | 47% | 52% | 1% |
| 278 m | 1.1 | 1.05 to 1.24 | 14% | 85% | 1% |
| 89 m | 1.0 | 0.87 to 1.25 | 0% | 99% | 1% |
| 89 m | 0.75 | 0.68 to 0.89 | 0% | 86% | 14% |
| 89 m | 1.3 | 1.08 to 1.75 | 0% | 95% | 5% |

So at 278 m a confirmation has an even chance if the echoes are right, and distances wrong by a quarter are never confirmed. At 89 m the test cannot confirm anything. **An undecided result is likely and is no success.**

## Attacks, all shown whatever they say

Arrivals dealt out again among the windows of a pair of recordings (must destroy the result). No bent frame for AMAR384. Without the distances of AMAR705. Before and from 5 November. Near and far whales, split at 3.2 km. Without the day with most windows. 900 m of water over AMAR705, as the archive lists. The landers held 89 m apart. The misfit for S held from 0.7 to 1.4.

If one of the parts says "wrong" while the whole says "confirmed", the page says so in its first lines. [A full run on made-up arrivals](try.txt) shows what the output looks like.

## What it cannot show

- It is one place, 12 days and distances up to about 6 km
- The speed of sound, 1,500 m/s, goes into the echoes and into the way between the landers alike
- It says nothing about whales and their neighbours, only about our ruler
