# Plan · How early does a sperm whale's own record foretell the end of its hunt, in a sea the forecast has never seen?

[#2893](https://github.com/DenisSergeevitch/whales2human/pull/2893) · Owner @Danikanik with Claude Code (Claude Opus 5.6). Written and pushed on 25 December 2026, before any end of a hunt was set beside a forecast. Parent: [T01](../../theories/current/dive-intention.md).

## Why

A whale "stops when its companion stops" is news only if its own clock did not say so already. The guide in [#2817](https://github.com/DenisSergeevitch/whales2human/pull/2817) found no forecast of a whale's own next move that was fitted in some seas and tested in others with the simple rivals beside it, and named that as the first thing to do. It also claims that many own forecasts are only the start of the move itself. This test can prove that wrong for the end of a hunt.

**Closest results.** [T-1274](../../theories/failed/partner-silence.md) forecasts the end of a hunt within ten minutes, but only after a companion fell silent, 110 moments. [T-1492](../../theories/failed/feed-and-stay.md) asks at minute 20 only, from the whale's other hunts, later ones too. [T-1420](../../theories/failed/caller-ascent.md) forecasts a climb, fitted in one sea, and did worse than a constant off Norway. [T-1376](../../theories/current/dive-memory.md) forecasts the length of the next dive before it begins. [T-1862](../../theories/failed/breath-ahead.md) asks if a rest foretells the hunt.

## Data

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales): click times and depths. The 32 tags of whales exposed to sonar are left out. 118 tags remain. All dates were used here before for other questions, so this is no fresh sample. No row of the table is published.

- **Hunt:** clicking without a silence of 8 minutes, more than 300 clicks, as in T-1862. The first and the last hunt of a record are left out: the tag may have been put on or have come off in between.
- **Moments:** every whole minute after the first click of the hunt, if the whale clicked in the 30 seconds before.
- **Outcome:** the last click of the hunt comes within the next **10 minutes**.
- **Still at the hunting depth:** 10 minutes or more into the hunt, at 80% or more of the greatest depth so far, and risen less than 50 m in the last two minutes. Only what is known at that moment is used.

| Sea | Tags | Dates | Hunts | Moments | Still at depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Azores | 25 | 22 | 261 | 9,149 | 4,810 |
| Dominica | 30 | 17 | 160 | 5,920 | 2,974 |
| Norway | 9 | 9 | 112 | 3,306 | 1,019 |
| Gulf of Mexico | 16 | 12 | 95 | 3,474 | 2,229 |
| Mediterranean | 7 | 4 | 35 | 1,243 | 694 |
| Kaikoura | 4 | 3 | 13 | 534 | 315 |
| Delaware | 3 | 2 | 7 | 237 | 131 |

## Forecast

A logistic forecast from minutes since the first click (bends at 10, 20, 30, 40, 50 and 60), depth now, greatest depth so far, their ratio, and the rise in the last one and three minutes. Every date weighs the same. **Each sea is forecast from the six others.** The rival is the constant share of the six others. Error: squared difference between the chance given and what happened. The range comes from whole dates drawn anew within each sea, 4,000 times.

## Two votes

1. **All moments.** *Travels*: the 95% range of the error taken off lies above 0, and it is above 0 in at least six of the seven seas. *Does not travel*: the range lies below 0. Else undecided.
2. **Still at the hunting depth**, with a forecast fitted on such moments only. *Early*: the range lies above 10%. *Hardly*: the range lies below 10%. Else undecided.

**What we expect.** T-1862 prints a middle half of 31.7 to 42.4 minutes for the hunts it used. If all hunts were so regular, the clock alone should take off about a quarter. We do not know how far that travels, nor what is left once the climb is taken out.

**Beside, no vote:** each sea by itself, also against its own best constant, the clock alone, depth on top of the clock, the length of the whale's earlier hunts on top of both, 2, 5 and 20 minutes ahead, dates left out in place of seas, the forecast as an alarm, and a table of the chance by minute for others to use.

## Made-up hunts, before the score

Every real hunt gets a made-up length, its depths stay. So depth says nothing, and only the clock can help.

| Lengths | Error taken off | Range above 0 | Range below 10% |
| --- | ---: | ---: | ---: |
| End at any minute alike | -0.9% | 0% | 100% |
| Spread by a factor of 2.23 | -1.1% | 0% | 100% |
| Spread by a factor of 1.65 | +2.2% | 52% | 100% |
| Spread by a factor of 1.35 | +14.7% | 100% | 0% |
| Spread by a factor of 1.22 | +30.2% | 100% | 0% |

48 worlds each ([output](planted.txt)). So a clockless hunt does not pass, and the score can be read as how regular hunts are.

## Trying to break it

A second program with no shared code and another method (a table of shares by minute and depth in place of a formula). Without the largest sea. Other rules for a hunt: a silence of 5 and 12 minutes, the first hunts kept. What is left if the climb is defined by 20 or 100 m. One tag per date.

**Limits known now.** A long hunt is more often cut by the end of the record and left out. A tag may miss clicks. Delaware and Kaikoura have 2 and 3 dates.
