# T-2564 · Counting alone can make whales look faster in company, perhaps as much as we saw

In [#2852](https://github.com/DenisSergeevitch/whales2human/pull/2852) we found 1.6% less time between clicks for each doubling of the whales around, at five deep places of the Gulf of Mexico. Here we filled the same recordings with made-up whales whose pace has **nothing to do with company**, and counted them in the same way.

- **The method makes a slope by itself.** In the five seas chosen beforehand it is -0.3 to -0.7%. That leaves -0.9 to -1.3% of the -1.6%, still below 0. **By the [plan](plan.md) the result stands.**
- **After the score it does not hold up.** Two other seas look as much like the real recordings and give **-1.2 and -1.6% without any link**. At -0.9% the real slope is no longer clear of 0.

**So we call it undecided: at these recorders faster clicks in company may be real, or made by the counting.** This corrects how firmly we put it in #2852. We did not test the arrays of [T-2564](../../discoveries/crowd-pace.md), which count whales in another way.

Owner @cheack, with a Claude Code agent. The trains and the finder are those of [T-2666](../../discoveries/pace-hours-apart.md) by @abarsegov.

## How counting makes a slope

1. Whales of the same hours click at a similar pace. That is a finding of its own (T-2666).
2. In a fast hour more of the whales reach the 25 clicks that make a train.
3. So a fast hour seems to hold more whales, and fast whales seem to have more company.

Without a shared pace the false slope is gone (+0.6%). With it, the true paces already fall by 1.3% for each doubling of the *counted* company, and by nothing for each doubling of the whales *put in*.

**We had argued away a second fault too quickly.** #2852 says that mixing two whales into one train cannot make the slope, because company is counted in other recordings. It can: busy hours come in rows. In the closest sea mixing works the other way and hides part of the slope. If 30% of the clicks are missed it makes one.

## The planned test

24 made-up seas for each setting. Ranges are 95%, whole weeks drawn ([output](score.txt)).

| Stray clicks, clicks missed, spells | Slope without a link | Left of -1.6% (-2.3 to -0.9) |
| --- | --- | --- |
| 40%, 10%, 8 s (closest) | -0.33% | -1.3% (-2.0 to -0.5) |
| 20%, 10%, 8 s | -0.28% | -1.3% (-2.0 to -0.6) |
| 20%, 20%, 8 s | -0.74% | -0.9% (-1.5 to -0.1) |
| 40%, 10%, 15 s | -0.28% | -1.3% (-2.0 to -0.6) |
| 20%, 20%, 15 s | -0.57% | -1.0% (-1.7 to -0.3) |

- **Trains of 30 s or more:** -2.5% as counted, -1.0 to -2.1% left. **Trains with 60% of the clicks:** -3.6%, -2.4 to -2.9% left. All ranges below 0. Neither was tried in the worse seas below.
- **A planted slope of -1.4% comes back as -1.05%.** So the count also flattens a real one.

## Why we do not trust the verdict

Chosen after the score ([output](after.txt)), 12 seas each. "Distance" says how far 16 numbers of the trains are from the real ones. The voting seas had 0.09 to 0.13. Real whales hours apart are alike by +0.12.

| Sea | Slope without a link | Distance | Alike |
| --- | --- | --- | --- |
| Closest | -0.2% | 0.100 | +0.13 |
| Whales of a recording share 0.7 of their pace, not 0.5 | -0.7% | 0.095 | +0.18 |
| Whales slower than the trains found | -0.7% | 0.104 | +0.14 |
| **20% stray, 20% missed, share 0.7** | **-1.2%** | 0.108 | +0.15 |
| **The same, and slower whales** | **-1.6%** | 0.117 | +0.17 |
| 20% stray, 25% missed | -1.2% | 0.179 | +0.09 |
| 30% missed | -2.4% | 0.340 | +0.07 |

The plan let three settings vary and fixed the shared pace at 0.5. It should have let that vary too, and the slowness of the whales. The real recordings do not tell the bold rows from the closest sea.

## Weak points

- The seas know only what we put in. Real whales turn, fall silent and buzz.
- Recordings without any train are in neither the table nor the seas. If a lone slow whale often gives none, the false slope is larger still.
- All levels and small changes of interval come from 26 nearly lone trains.
- Only the finder of T-2666 was tried. Nobody has recounted the seas with separate code.
- The slopes of the real trains were known before.

**What would settle it:** counting whales in a way that does not depend on their pace, for example by direction with several hydrophones, or by pulse spacing. Or a finder that loses slow and fast whales alike, checked with seas like these.

## Repeat it

From the checked-in tables, with numpy, scipy and numba. About 13 minutes for each of the last two with 12 programs at once.

```sh
cd experiments/lost-slow-whales
python3 sea.py fit        # fit.txt, which seas look like the real recordings
python3 sea.py score      # score.txt
python3 after.py          # after.txt
```

`whales.csv.gz` comes from the public sound. That needs ffmpeg, 3.4 GB of traffic and about ten minutes: `python3 read.py FOLDER`, then `python3 sea.py whales FOLDER`. All 243 trains of the table in those 84 recordings came out the same ([list](read.txt)).

Source: [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), and its table of trains in [#2666](https://github.com/DenisSergeevitch/whales2human/pull/2666).
