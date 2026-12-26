# Plan · Does a sperm whale's own record foretell when its next hunt begins, in a sea the forecast has never seen?

[#2907](https://github.com/DenisSergeevitch/whales2human/pull/2907) · Owner @Danikanik with Claude Code (Claude Opus 5.6). Written and pushed on 25 December 2026, before any beginning of a hunt was set beside a forecast. Parent: [T01](../../theories/current/dive-intention.md).

## Why

"The whale went down after a call" is news only if its own clock did not say so already. For the end of a hunt that clock is now known: it takes 44% off the error of a constant in seas it has never seen ([#2893](https://github.com/DenisSergeevitch/whales2human/pull/2893)). For the other half of a whale's day, the rest between two hunts, there is none. The guide in [#2817](https://github.com/DenisSergeevitch/whales2human/pull/2817) lists it as open. Most calls are made in that half, so this is where a listener test needs its rival.

**Closest results.** [T-1862](../../theories/failed/breath-ahead.md) finds rests 19% longer for each kilometre the last hunt was deeper. [T-1376](../../theories/current/dive-memory.md) finds that a whale's own average rest helps no better than that of other whales. [T-1577](../../theories/current/next-move.md) and [T-1667](../../theories/current/listener-map.md) forecast the departure from the surface off Dominica with a clock fitted there. [T-577](../../theories/failed/own-return-clock.md) repeats each animal's last interval. None says in minutes, in several seas, how much is known before the whale goes.

## Data

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales): click times and depths. The 32 tags of whales exposed to sonar are left out. All dates were used here before for other questions, so this is no fresh sample. No row of the table is published.

- **Hunt:** clicking without a silence of 8 minutes, more than 300 clicks, as in T-1862 and #2893.
- **Rest:** from the last click of a hunt to the first click of the next one. The way up and the way down are in it.
- **Moments:** every whole minute of a rest from the eighth, if the whale has been silent for the last eight minutes. Before that nobody can know that the hunt is over.
- **Outcome:** the next hunt begins within **5 minutes**.
- **A long stay:** 20 minutes or more after the last click.

| Sea | Tags | Dates | Rests | Moments | In long stays | Long stays |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Azores | 26 | 23 | 288 | 5,729 | 3,090 | 67 |
| Dominica | 31 | 18 | 191 | 3,901 | 1,865 | 89 |
| Norway | 9 | 9 | 121 | 915 | 409 | 9 |
| Gulf of Mexico | 20 | 16 | 115 | 2,221 | 1,153 | 25 |
| Mediterranean | 7 | 4 | 42 | 324 | 11 | 4 |
| Kaikoura | 5 | 4 | 18 | 287 | 96 | 11 |
| Delaware | 6 | 4 | 13 | 121 | 0 | 0 |

## Forecast

A logistic forecast from the minutes since the last click (on a log scale, bends at 12, 16, 20, 30, 45, 60 and 120), the greatest depth of the last hunt and the depth of its last click. Every date weighs the same. **Each sea is forecast from the others.** The rival is the constant share of the others. Error: squared difference between the chance given and what happened. The range comes from leaving out one date at a time, with Student's t, because few dates drawn anew give too narrow a range ([T-2775](https://github.com/DenisSergeevitch/whales2human/pull/2775)).

## Two votes

1. **All moments.** *Travels*: the 95% range of the error taken off lies above 0, and it is above 0 in at least six of the seven seas. *Does not travel*: the range lies below 0. Else undecided.
2. **Long stays**, with a forecast fitted on such moments only. *Useful*: the range lies above 10%. *Hardly*: the range lies below 10%. Else undecided.

**What we expect.** Vote 1 travels, vote 2 says hardly: once a whale stays up, its clock should have little to say. The count above had already shown us that about one rest in four lasts 20 minutes or more. That is why the limit is there.

**Beside, no vote:** each sea by itself, also against its own best constant, the clock alone, depth on top of it, the whale's own earlier rests on top of both, 2 and 10 minutes ahead, dates left out in place of seas, and a table of the chance by minute for others to use.

## Made-up rests, before the score

Every rest gets a made-up length, its depths stay. So depth says nothing, and only the clock can help. 48 worlds each ([output](planted.txt)).

| Rests | All moments: error taken off | Range above 0 | Long stays: error taken off | Range above 10% | Range below 10% |
| --- | ---: | ---: | ---: | ---: | ---: |
| End at any minute alike | -0.8% | 0% | -0.1% | 0% | 100% |
| Time beyond 8 min spread by a factor of 4.48 | +8.7% | 98% | +5.7% | 0% | 48% |
| by a factor of 2.72 | +1.0% | 25% | +2.7% | 0% | 85% |
| by a factor of 2.01 | +2.0% | 52% | +0.4% | 0% | 100% |
| by a factor of 1.65 | +11.7% | 100% | -0.9% | 0% | 100% |
| by a factor of 1.35 | +36.0% | 100% | -1.0% | 0% | 100% |

So a rest without a clock does not pass vote 1. *Useful* in vote 2 was never reached here: none of these worlds has regular long stays, so we do not know how well vote 2 would find them.

## Trying to break it

A second program with no shared code and another method (a table of shares by minute in place of a formula). Without the largest sea. Other rules for a hunt: a silence of 5 and 12 minutes. Long stays from 15 and 30 minutes. One tag per date. Clicks inside a rest that made no hunt ignored.

**Limits known now.** A rest that the end of the record cuts is not counted, so long stays are too few. Clicks do not tell when the whale is at the surface, so the way up and down is part of the clock. A tag may miss clicks.
