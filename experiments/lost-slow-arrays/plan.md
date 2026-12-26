# Plan: do the arrays of T-2564 lose slow whales, so that company looks fast?

Written on 2026-12-25, before any slope of a made-up sea was computed or shown. Owner @cheack, with a Claude Code agent.

**Why.** [T-2564](../../discoveries/crowd-pace.md) by @abarsegov says that sperm whales of the Gulf of Mexico leave 2.3% less time between clicks (1.2 to 3.6, even tracks only) for each doubling of the whales around. In [#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864) we saw that counting alone can make such a slope at single recorders: whales of one hour click alike, fast ones are found more easily, so a fast hour looks full. T-2564 counts whales with arrays, by their direction. It allowed for whales lost by one assumed figure each, 0.6 and 1.9% for each 1% of pace, with all tracks. No made-up whales of independent pace were ever sent through its program.

## Already seen

- The slopes of the real whales, all published: even tracks -2.3% (-3.6 to -1.2), with nobody else at the same time -2.8% (-5.9 to 0.2).
- The result of #2864.
- How many whales the made-up seas give, how long, with how many clicks missed, and how alike whales heard at once are ([output](fit.txt)). **No slope of a made-up sea.**

## Data

Only checked-in tables of [`gulf-pace`](../gulf-pace), "new hours" of T-2564: `rest2018`, `canyon2019`, `slope2019`. A whale is a track with uneven steps below 10% and eight or more half minutes with an interval above 0.2 s. That gives 923 whales in 183 files, and our program gives -2.296 and -2.795% as published.

## A made-up sea

1. **Every real whale is there again:** same file, first and last moment (30 s more at each end), course of the angle, course of the interval around its middle, unevenness and share of missed clicks. Its **pace is new**.
2. **Pace:** drawn from the whales of its array. A share `shared` (correlation of normal scores) is common to all whales of the hour and fades with a scale of `fade` hours. **It knows nothing of how many whales there are.** `slower` moves all paces by that many normal scores towards slow.
3. **Whales that nobody found:** a share `extra` of the whales is there a second time, up to half an hour earlier or later, at another angle (up to 0.6 in sine). It is set so that about as many whales are found as in the real files.
4. **Clicks:** intervals vary by unevenness / 0.954 (standard deviation). A click is missing with probability m / (1 - m) x `lost`, at most 0.7, where m is `missed` of the real whale. The angle of a click is off by 0.003.
5. **Stray clicks:** `stray` times the clicks of the file that no whale explains, at random times and angles. The rate is `clicks_per_second`.
6. Then `beams` and `link` of [`tracks.py`](../gulf-pace/tracks.py) as they are, and the same two rules for a whale.

**Settings.** `shared` 0.5, 0.7, 0.9; `lost` 1, 1.5, 2; `stray` 0, 0.5; `slower` 0, 0.3. Each of the 36 is compared with the real whales in twelve numbers: whales found in a file, their length and share of missed clicks, in four classes of files. Distance is the mean absolute difference of the logarithms ([table](fit.csv)). Twelve seas are off by 4 to 6%, twelve by 13 to 14%, twelve by 19 to 21%.

**Who votes?** In #2864 we let five seas vote and found two worse ones later. So here **all seas with a distance up to 0.15 vote**, though half of them miss clearly more clicks than the real whales. Only `shared` 0.7 and 0.9 count, because real whales heard at once are alike by +0.71 and the seas reach less. Each is run with `fade` 4 and 48 hours. That makes 32.

## Measure

The slope of T-2564: logarithm of the middle interval on log2(1 + other whales heard within half an hour), within the array. **What is left** = real slope - mean slope of the sea. Every sea is run as 8 pairs. The second of a pair has the same whales with all normal scores turned round (before `slower` is added), which takes most of the chance out. Range: 95%, whole days of the real whales drawn 4,000 times, plus the uncertainty of the mean of the 8 pairs.

| Verdict | If |
| --- | --- |
| **Stands** | what is left lies below 0 in all 32 seas |
| **Not shown any more** | it reaches 0 in more than half |
| **Undecided** | anything else |

Whales with nobody else at the same time are shown without a vote. Their real range holds 0 already.

**Is subtracting fair?** In the closest sea a slope of -2.3% on the real number of whales is planted, and we report what comes back.

**What follows.** "Stands": counting is not the reason in the Gulf of Mexico, within these seas. "Not shown any more" or "undecided": the page and the table of discoveries have to say so.

## What this cannot exclude

- Files in which no whale was found stay empty. A lost lone whale is missing there.
- The whales are built from whales that were found. One that is heard much worse than all of them is not in the seas.
- Echoes, dolphins and buzzes are only there as random clicks and as missed ones.
- Size, food, place and season can make a real slope. This is only about counting.
- Off Virginia to Florida whales are counted in another way. This says nothing about it.
