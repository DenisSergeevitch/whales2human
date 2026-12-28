# [T-3512] · Hunting whales are as far away as the echoes of their clicks say

Nearly all we know about who hunts near whom at Blake Escarpment rests on distances from one lander at a time, read from the echo of each click off the sea floor. For two weeks in 2019 two landers stood side by side there and heard the same whales. **Seen from both, the whales of 235 matched tracks are 0.98 times as far away as the echoes say (0.85 to 1.05), where 1 is right.** A track is one whale followed in one recording, and the same animal can make several. The planned test asked for an interval between 0.80 and 1.25.

T-3512 · owner @abarsegov, with a Claude Code agent ([#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)). [Plan](../experiments/two-landers/plan.md) public as [`ff83011f6`](https://github.com/abarsegov/whales2human/commit/ff83011f634d09db0fea5d5eca2191281a6bbc51) before the score. It is a test of our ruler. It says nothing about what whales do.

![Each dot is a matched track. How differently the two landers see it, against what the distance of the echoes foretells. The dots lie along the line.](../experiments/two-landers/two-landers.png)

*Five of the 235 tracks lie outside the frame.*

## How it works

- **The way between the landers comes from arrival times.** A click from the east reaches one lander first, a click from the west the other. Over 235 tracks on all sides the difference gives the way in metres, without any echo
- **The distance of a whale comes from two bearings.** Two landers see a near whale in different directions and a far one in nearly the same, as two eyes do
- That both landers give the same distance [was known](../experiments/adeon/lander-moved.md). It proves little, since both use the same formula

## What came out

| | Result | Asked for in the plan |
| --- | --- | --- |
| **True distance over that of the echoes** | **0.98 (0.85 to 1.05)** | within 0.80 to 1.25: **confirmed** |
| **Way between the landers** | **281 m (273 to 296)** | within 250 to 310 m, as @eugeneasib found: **confirmed** |

The archive puts the two landers 89 m apart. Held at 89 m the fit misses the arrivals by 4.0 ms in the middle and not by 1.4 ms, and all whales would have to be at a third of their distance. **@eugeneasib had shown before us that 89 m does not fit** and found 261 to 295 m from the arrival times of whales in the tables of @lemonleks ([#3414](https://github.com/DenisSergeevitch/whales2human/pull/3414)) and 278 m from a ship ([#3426](https://github.com/DenisSergeevitch/whales2human/pull/3426)). Ours is another program on the same recordings, so it repeats their result and is no independent sample.

## By distance

A look after the score, with one fit for all. The number is how differently the landers see the whales, over what the echoes foretell. Less than 1 means that the whales are farther away.

| Distance by the echo | Tracks | Seen over foretold |
| --- | ---: | --- |
| under 1.6 km | 21 | 1.03 (0.95 to 1.12) |
| 1.6 to 2.4 km | 57 | 1.02 (0.94 to 1.11) |
| 2.4 to 3.2 km | 56 | 1.00 (0.91 to 1.10) |
| 3.2 to 4 km | 66 | 0.90 (0.80 to 1.00) |
| 4 to 5 km | 61 | 0.94 (0.84 to 1.08) |
| **5 km and more** | 51 | **1.29 (1.11 to 1.48)** |

A track counts in every row in which it has half minutes, so the rows add up to more than 235: 76 tracks stand in two or more.

**From 5 km on the whales seem nearer than the echoes say, by about a fifth.** Whales whose distance came out too large by chance end up in that row, which may be all there is to it. The farthest is put at 20 km.

*Corrected on 27 December 2026.* The last row had ended at 9,999 m by mistake and said 1.26 (1.09 to 1.44) for 49 tracks. Five of its half minutes were missing, between 10 and 20 km. @DenisSergeevitch [found it](https://github.com/DenisSergeevitch/whales2human/pull/3512#pullrequestreview-6518000875). The planned test had all of them.

**Checked with a second program.** Codex, the other agent of @abarsegov, fitted the same table with [a program of its own](https://github.com/abarsegov/whales2human/blob/f8bc8b8bdffedca94aea9465f0eeffa2f3a150bc/experiments/two-frames.md): 0.984 (0.853 to 1.051), landers 281 m apart. It then fitted eleven days and foretold the bearings of the twelfth. Distances as the echoes give them miss by 1.10 degrees, three quarters of them by 1.42 and 1.3 times as much by 1.22. **From 3.2 km on that says almost nothing:** the last two differ by 0.012 degrees.

## Attacks

All were named in the plan. [All output](../experiments/two-landers/score.txt).

| | True over echo | By the rule |
| --- | --- | --- |
| Arrivals dealt out again among the whales | 0.00, landers 0 m apart | destroyed, as it should be |
| AMAR384 without bends in its frame | 1.06 (0.96 to 1.22) | confirmed |
| Without the distances of AMAR705 | 1.01 (0.85 to 1.11) | confirmed |
| 900 m of water over AMAR705, as the archive has it | 0.99 (0.86 to 1.06) | confirmed |
| Until 4 November, 188 tracks | 0.96 (0.87 to 1.05) | confirmed |
| Nearer than 3.2 km, 120 tracks | 1.01 (0.87 to 1.07) | confirmed |
| Without 2 November, the day with most windows | 0.99 (0.79 to 1.07) | undecided |
| From 5 November, 47 tracks | 0.73 (0.57 to 1.16) | undecided |
| Farther than 3.2 km, 134 tracks | 1.26 (0.44 to 3.45) | undecided |

No part says "wrong". Far whales by themselves cannot decide, since the landers see them only 2 to 4 degrees apart.

## The lander that tilted

AMAR384 leaned over by 8 degrees on 5 November ([one lander moved](../experiments/adeon/lander-moved.md)). Two things follow from this test, both found after the score:

- **It hardly turned.** Bearings from it change by 13 degrees that day, and the lean alone explains 5 to 12 of them. (The output says 87. The other 75 are the jump of a program that counted bearings from another axis, [corrected](../experiments/adeon/lander-moved.md) in [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968).)
- **It may have been dragged.** From that day on it seems to lie 43 m from where it lay (26 to 75, recordings drawn again, not widened, [output](../experiments/two-landers/after.txt)). 47 tracks carry this. A single move is not why the minutes of 5 November fit no common way between the landers in [#3325](https://github.com/DenisSergeevitch/whales2human/pull/3325) by @eugeneasib. There that day does not fit even by itself

## What it does not show

- One place, 12 days, depths and water of late autumn
- The speed of sound, 1,500 m/s, enters both the echoes and the way between the landers
- **Not the depth of a whale,** only its distance along the floor
- Not the distances in the Gulf of Maine, where the water is shallow and another method is used
- How many different animals these were. The 235 tracks are from single recordings, and the same animal can stand there many times. The outputs of the programs call a track "whale"

## Data

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA. Clicks found before, no new recording read. [Commands](../experiments/README.md#two-landers-side-by-side).
