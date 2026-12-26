# Plan · Two whales end their hunts close together. How much of that is their clocks, and is anything left?

[#2899](https://github.com/DenisSergeevitch/whales2human/pull/2899) · Owner @Danikanik with Claude Code (Claude Opus 5.6). Written and pushed on 25 December 2026, before the ends of any two whales were compared in this program. Parent: [T01](../../theories/current/dive-intention.md).

## Why

In [#2893](https://github.com/DenisSergeevitch/whales2human/pull/2893) two whales that never met, set to begin a hunt at the same minute, ended it within five minutes of each other in 41% of cases. So "they stopped together" proves little. Seven tests here asked if companions end together or if one stops once the other has: [T-1229](../../theories/current/companion-stop.md), [T-1274](../../theories/failed/partner-silence.md), [T-1328](../../theories/current/silence-or-schedule.md), [T-1434](../../theories/failed/end-together.md), [#2477](https://github.com/DenisSergeevitch/whales2human/pull/2477), [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501) and [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405). Each used a few pairs, its own score and its own idea of chance. None settled it. Whales followed by sound gave +8.0 in 100 pairs (-0.7 to +16.9) in the Gulf of Mexico ([#2599](https://github.com/DenisSergeevitch/whales2human/pull/2599)) and +1.1 (-0.9 to +3.2) off Oregon ([#2782](https://github.com/DenisSergeevitch/whales2human/pull/2782), open).

**This plan puts every tagged pair with a known clock into one count, in the unit of the last two, and peels off the simple reasons one by one.**

**This is no fresh sample.** All these pairs were scored before, and we know much of what they gave: the four whales of the Gulf of California came up within two minutes of each other about 50 times in all, more than by chance, and the pairs off Dominica leaned the same way without passing. What was never counted is all of them together, and what is left within the same hours in this unit. A positive answer would sum up old leads and confirm none.

## Data

| | Whales | Dives | Pairs of dives | Blocks | A dive lasts |
| --- | ---: | ---: | ---: | ---: | --- |
| Dominica, 2014 and 2015, depth record ([S06](../../SOURCES.md#s06-depth-and-posture)) | 17 | 99 | 38 | 8 dates | 10 m to 10 m |
| Gulf of California, March 2007, depth record (Irvine and others 2019, [table](../company-below/dives.csv)) | 4 | 252 | 246 | 5 half days | 10 m to 10 m |
| Azores, Gulf of Mexico, Dominica 2018, clicks ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) | 11 | 82 | 29 | 5 dates | first to last click |

[Output](count.txt). *Noted after the score:* the 5 are four half days, and one block that holds the 18 pairs of 4405843 with 4405963 by mistake. The page gives the score without this mistake. Depth is preferred because one click may be listed for both whales, which makes false common ends. Where only clicks exist, hunts that begin or end within a minute of such clicks are left out, as in T-1328. Depth records are repaired and end where the tag came off ([tools/s06.py](https://github.com/DenisSergeevitch/whales2human/blob/main/tools/s06.md)). Off Norway no pair is used: most were kilometres apart, and one whale of each was exposed to sonar or the clock is unsure. Clocks: shared clicks (T-1229), cameras for three dates ([#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023)), and start times to the minute for the two Azores dates of 2010.

## The count

**A pair** is a dive of one whale and the nearest one of the other, begun within 25 minutes. Pairs are chosen by their beginnings only. **Together** means that the two end within **5 minutes** of each other. How often would that happen with the same beginnings if each whale's dive lasted as long as

1. a dive of **other whales on other days** in the same kind of record, every day alike,
2. one of **the same whale's other dives**,
3. one of the same whale's other dives **begun within three hours**?

A stand-in dive must end before the whale's next one begins. This is worked out exactly, without random draws. From 1 to 2 the whale and its day are taken out, from 2 to 3 the slow change over the day. **What is left after 3 belongs to that very dive**: company, food met together, sound, or anything else that lasts under some hours. The count cannot tell these apart.

Range: leave out one block at a time (jackknife for blocks of unequal size, Student's t). With 18 blocks this is wider than drawing days anew, see [#2775](https://github.com/DenisSergeevitch/whales2human/pull/2775).

## Two votes, on what is left after 3

1. **All pairs.** *More than their clocks*: the 95% range lies above 0. *A habit of one in ten excluded*: it lies below 6.7 in 100, which is what one pair in ten would give. Else undecided.
2. **Without the Gulf of California**, which holds 79% of the pairs. *Seen elsewhere too*: the range lies above 0. Else *not shown elsewhere*. This vote is weak, see below, so a miss says little.

**What we expect.** More than the clocks in the Gulf of California. We do not know if it stays within the hours, nor if it is seen elsewhere.

**Beside, no vote:** each kind of record, pairs begun within 2, 2 to 15 and 15 to 25 minutes, ends within 2 and 10 minutes.

## Made-up ends, before the score

Each whale's dive times are dealt anew over its own beginnings, so that nobody follows anybody. Then in a share of the pairs the whale that would stay longer comes up within three minutes of the other. 400 worlds each, [output](planted.txt).

| Pairs that follow | Left after 3, all pairs | Range above 0 | Range below 6.7 | Vote 2 passes |
| --- | ---: | ---: | ---: | ---: |
| none | +0.1 | 2% | 81% | 1% |
| 10% | +6.7 | 70% | 5% | 17% |
| 20% | +13.7 | 100% | 0% | 50% |
| 30% | +20.6 | 100% | 0% | 84% |

## Trying to break it

A second program without shared code. Without each block. The two hours or six in place of three. A dealt chance (random orders within the hours) beside the exact one. Dominica by clicks. Only pairs in which the whale left behind was still below when the first one ended. Pairs set against the companion's *next* dive.

**Limits known now.** Four whales give most of the pairs. How far apart two whales were is mostly unknown. Three hours hold only a few dives of a whale, so the third stand-in is rough.
