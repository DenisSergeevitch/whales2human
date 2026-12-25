# Plan: can the way we count make fast clicks in company at the deep Gulf recorders?

Written on 2026-12-25, before the slope of any made-up sea was computed. Owner @cheack, with a Claude Code agent.

**Why.** In [#2852](https://github.com/DenisSergeevitch/whales2human/pull/2852) we found 1.6% less time between clicks (0.9 to 2.3) for each doubling of the whales around, at five deep places of the Gulf of Mexico. It supports [T-2564](../../discoveries/crowd-pace.md) by @abarsegov. It left one rival open: slow whales may be lost more often in a crowd. There is a second one that we argued away too quickly. Company was counted in *other* recordings, so we wrote that mixing two whales into one train cannot make the slope. But busy hours come in rows. A recording with busy neighbours is busy itself, and its trains are mixed more often. If mixing makes trains faster, that alone gives a slope.

**The idea.** Fill the same recordings with made-up whales whose pace has nothing to do with company. Run the same train finder and the same count. Whatever slope comes out is made by the method.

## Already seen

- The slopes of the real recordings, from #2852: all trains -1.6%, trains of 30 s or more -2.5%, trains with 60% of the clicks -3.6%.
- While building the program we printed, once, the middle pace by clicks in the recording for a few made-up seas without a link. It fell from 0.546 s in quiet recordings to 0.521 s in busy ones. The real ones fall from 0.531 to 0.491 s. **So we expect the method to make part of the slope.** The seas have changed since. No slope on company was computed.

## Data

- [`trains.csv.gz`](../deep-gulf/trains.csv.gz) of [T-2666](../deep-gulf/plan.md): deployments `dep02`, `dep03` and `dep04`, without the files of `dep04_s9` from 2 April 2020 on, which repeat others. 7,732 recordings with a train.
- **From the public sound** ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)): six recordings of each of the fourteen deployments, drawn with seed 11 among those with a train, first 40 MB (about two minutes). [`read.py`](read.py) runs the finder of T-2666 and gives all 243 trains of the table again ([list](read.txt)). Kept are click times and levels, and of these only [`whales.csv.gz`](whales.csv.gz): 26 nearly lone trains, step by step in level and interval, and the levels of the clicks in no train.
- A nearly lone train has 25 clicks or more, 50% or more of the clicks while it lasts, more than 20 steps within a factor e^0.4 of its middle interval, and those steps differ from the next by less than 4.5% (median).

## A made-up sea

Every real recording keeps its place, hour and number of clicks N.

1. **Stray clicks:** a random number around `stray` x N, at random times in 110 s, with levels drawn from clicks in no train.
2. **Whales:** N x (1 - `stray`) divided by the clicks one whale gives, rounded, at least one. One whale gives 110 s / mean pace x (1 - `lost`) / 2.
3. **Pace of a whale:** drawn from the even trains of its deployment. Whales of one recording share `shared` = 0.5 of it (as a correlation of normal scores), and this common part fades between recordings with a scale of 4 hours. **It does not depend on how many whales there are.**
4. **Clicks of a whale:** levels and small changes of interval run to and fro along a random nearly lone train. It is heard in spells with gaps between, both of random length, `spell` seconds on average. A share `lost` of its clicks is missing.
5. **What the recorder keeps:** clicks of 14 dB or more over the background, and of clicks within 30 ms only the loudest.
6. Then the train finder of T-2666 as it is: 14 clicks for a chain, six chains at most, trains of 25 clicks or more kept, no train in recordings with over 3,000 clicks.

**Which seas?** 27 combinations of `stray` (0.2, 0.4, 0.6), `lost` (0, 0.1, 0.2) and `spell` (8, 15, 30 s) were compared with the real recordings in 16 numbers: even trains a recording, their clicks, their share of the clicks and their length, each in four classes of N. **The five closest vote** ([output](fit.txt)): they are off by 9 to 13% on average. An earlier search with fewer nearly lone trains had shown that seas without gaps fit badly. Whales hours apart are as alike in them as in the real ones (+0.09 to +0.15 against +0.12).

## Measure

The slope is that of #2852: logarithm of the pace on log2(1 + even trains in other recordings of the deployment that begin 0.5 to 3.1 hours away), both less the mean of the deployment, recordings weighing alike, for even trains (`jitter` below 0.045) with a pace below 1.2 s, without days on which the arrays of T-2564 heard whales near. It is taken from real and made-up trains by the same function.

**What is left** = real slope - mean slope of 24 made-up seas. Range: 95%, whole calendar weeks of the real recordings drawn 4,000 times, with the uncertainty of the mean of the seas added.

| | Trains |
| --- | --- |
| **A, votes** | all, as planned in #2852 |
| L, no vote | 30 s or more, here and in the company |
| B, no vote | 60% or more of the clicks while they last |

| Verdict | If |
| --- | --- |
| **Stands** | what is left of A lies below 0 in all five seas |
| **Not shown any more** | it holds 0 in the closest sea |
| **Depends on the sea** | anything else |

With "not shown any more" the result of #2852 is withdrawn to "not shown" there. With "depends on the sea" it becomes "undecided".

**Is subtracting fair?** In 24 seas with the closest setting a slope of -1.4% on the real count of company is planted. We report what comes back.

## What this cannot exclude

- Whales that no recording has a train of are missing from the table and from the seas. If a lone slow whale often gives no train at all, the bias is larger than here.
- Real paces are drawn from trains that the finder kept, so the slowest whales are too rare in the seas.
- The number of whales is taken from the number of clicks. Dolphins and echoes are only in the seas as random clicks.
- A real slope could also come from food, place, size or season. This plan is only about the counting.

**Added on 2026-12-25, 06:04 UTC, before any slope of a made-up sea was seen:** the nearly lone trains were missing in the first commit, because this repository leaves out files of their kind. They are now a table with the same values.
