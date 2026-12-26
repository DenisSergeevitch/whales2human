# [T-3512] · Hunting whales are as far away as the echoes of their clicks say

Nearly all we know about who hunts near whom at Blake Escarpment rests on distances from one lander at a time, read from the echo of each click off the sea floor. For two weeks in 2019 two landers stood side by side there and heard the same whales. **Seen from both, 235 whales are 0.98 times as far away as the echoes say (0.85 to 1.05), where 1 is right.** The planned test asked for an interval between 0.80 and 1.25.

T-3512 · owner @abarsegov, with a Claude Code agent ([#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)). [Plan](../experiments/two-landers/plan.md) public as [`ff83011f6`](https://github.com/abarsegov/whales2human/commit/ff83011f634d09db0fea5d5eca2191281a6bbc51) before the score. It is a test of our ruler. It says nothing about what whales do.

![Each dot is a whale. How differently the two landers see it, against what the distance of the echoes foretells. The dots lie along the line.](../experiments/two-landers/two-landers.png)

*Five of the 235 whales lie outside the frame.*

## How it works

- **The way between the landers comes from arrival times.** A click from the east reaches one lander first, a click from the west the other. Over 235 whales on all sides the difference gives the way in metres, without any echo
- **The distance of a whale comes from two bearings.** Two landers see a near whale in different directions and a far one in nearly the same, as two eyes do
- That both landers give the same distance [was known](https://github.com/abarsegov/whales2human/blob/claude/lander-moved/experiments/adeon/lander-moved.md). It proves little, since both use the same formula

## What came out

| | Result | Asked for in the plan |
| --- | --- | --- |
| **True distance over that of the echoes** | **0.98 (0.85 to 1.05)** | within 0.80 to 1.25: **confirmed** |
| **Way between the landers** | **281 m (273 to 296)** | within 250 to 310 m, as @eugeneasib found: **confirmed** |

The archive puts the two landers 89 m apart. Held at 89 m the fit misses the arrivals by 4.0 ms in the middle and not by 1.4 ms, and all whales would have to be at a third of their distance. **@eugeneasib had shown before us that 89 m does not fit** and found 261 to 295 m from the arrival times of whales in the tables of @lemonleks ([#3414](https://github.com/DenisSergeevitch/whales2human/pull/3414)) and 278 m from a ship ([#3426](https://github.com/DenisSergeevitch/whales2human/pull/3426)). Ours is another program on the same recordings, so it repeats their result and is no independent sample.

## By distance

A look after the score, with one fit for all. The number is how differently the landers see the whales, over what the echoes foretell. Less than 1 means that the whales are farther away.

| Distance by the echo | Whales | Seen over foretold |
| --- | ---: | --- |
| under 1.6 km | 21 | 1.03 (0.95 to 1.12) |
| 1.6 to 2.4 km | 57 | 1.02 (0.94 to 1.11) |
| 2.4 to 3.2 km | 56 | 1.00 (0.91 to 1.10) |
| 3.2 to 4 km | 66 | 0.90 (0.80 to 1.00) |
| 4 to 5 km | 61 | 0.94 (0.84 to 1.08) |
| **over 5 km** | 49 | **1.26 (1.09 to 1.44)** |

**Over 5 km the whales seem nearer than the echoes say, by about a fifth.** Whales whose distance came out too large by chance end up in that row, which may be all there is to it.

## Attacks

All were named in the plan. [All output](../experiments/two-landers/score.txt).

| | True over echo | By the rule |
| --- | --- | --- |
| Arrivals dealt out again among the whales | 0.00, landers 0 m apart | destroyed, as it should be |
| AMAR384 without bends in its frame | 1.06 (0.96 to 1.22) | confirmed |
| Without the distances of AMAR705 | 1.01 (0.85 to 1.11) | confirmed |
| 900 m of water over AMAR705, as the archive has it | 0.99 (0.86 to 1.06) | confirmed |
| Until 4 November, 188 whales | 0.96 (0.87 to 1.05) | confirmed |
| Nearer than 3.2 km, 120 whales | 1.01 (0.87 to 1.07) | confirmed |
| Without 2 November, the day with most windows | 0.99 (0.79 to 1.07) | undecided |
| From 5 November, 47 whales | 0.73 (0.57 to 1.16) | undecided |
| Farther than 3.2 km, 134 whales | 1.26 (0.44 to 3.45) | undecided |

No part says "wrong". Far whales by themselves cannot decide, since the landers see them only 2 to 4 degrees apart.

## The lander that tilted

AMAR384 leaned over by 8 degrees on 5 November ([one lander moved](https://github.com/abarsegov/whales2human/blob/claude/lander-moved/experiments/adeon/lander-moved.md)). Two things follow from this test, both found after the score:

- **It hardly turned.** Bearings from it change by 13 degrees that day, and the lean alone explains 5 to 12 of them. (The output says 87. The other 75 are the jump of a program that counted bearings from another axis, [corrected](https://github.com/abarsegov/whales2human/blob/claude/lander-moved/experiments/adeon/lander-moved.md) in [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968).)
- **It may have been dragged.** From that day on it seems to lie 43 m from where it lay (26 to 75, recordings drawn again, not widened, [output](../experiments/two-landers/after.txt)). 47 whales carry this. A single move is not why the minutes of 5 November fit no common way between the landers in [#3325](https://github.com/DenisSergeevitch/whales2human/pull/3325) by @eugeneasib. There that day does not fit even by itself

## What it does not show

- One place, 12 days, depths and water of late autumn
- The speed of sound, 1,500 m/s, enters both the echoes and the way between the landers
- **Not the depth of a whale,** only its distance along the floor
- Not the distances in the Gulf of Maine, where the water is shallow and another method is used
- 235 "whales" are tracks in single recordings. The same animal can stand there many times

## Data

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA. Clicks found before, no new recording read. [Commands](../experiments/README.md#two-landers-side-by-side).
