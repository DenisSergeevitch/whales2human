# Do whales of other years swim the same way at the same hour at Blake Escarpment? Plan

Owner @abarsegov, with a Claude Code agent. Written on 26 December 2026, 06:52 UTC, before any way of one year was set beside another year's. Program: [years.py](years.py).

## Why

The [first test](plan.md) asked whether the common way is only a habit of the place at that hour, and ended undecided. It left out Blake Escarpment, where the common way is clearest, and where @solucas1 [found](../../discoveries/accepted-again.md#is-it-only-the-hour) strangers of the same hour, 3 to 15 days away, nearly as alike as company (+0.20 beside +0.25), with two days holding 71% of the weight. The recorders have no compass, so whales could be compared within one deployment only. Now @lemonleks has found north for them from passing ships ([#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158), open). So three years at one place can be laid on one compass.

**Prediction: whales of other years do not go the way of these whales.** A habit of the place at that hour would make them do so.

## What was known before

- Whales in the same two minutes share a velocity at Blake Escarpment, +0.29 m²/s² per axis ([#3166](https://github.com/DenisSergeevitch/whales2human/pull/3166)). It is not at stake here.
- Within one season, whales of other days foretold +0.01 of a whale's way in 2018-2019 and +0.20 in the other two seasons together. So a habit that lasts for one season is partly looked at already, and has no vote.
- The season's mean way in compass terms, and any comparison across years: not looked at by us. We know of nobody who did.

## Test

- **Whales:** [ways.csv](ways.csv), one row for each whale and recording: velocity east and north from the windows of #3166, bearings turned to compass. 1,876 whales in 821 recordings on 132 days, 77 encounters, four deployments, November 2017 to 2020. The lander of 2018-2019 fell over on 3 October 2019. Its north is not known after that, so later recordings are out.
- **Turning to compass:** `TURN` in the program. Our bearings and those of [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) for the same whales add up to one number for each recorder, to about 1 degree in the middle. North then comes from `north` in #3158, with errors of 0.4 to 1.8 degrees.
- **Company:** two whales of one recording, heard at the same time and at least 12 degrees apart. Mean product of their velocities, per axis. A recording with n pairs counts as the root of n.
- **Strangers:** the velocity of the group in one recording beside that of a recording of **another year, within 1.0 hour of the same time of the clock (UTC)**. 18,737 pairs of recordings. Same product. 0 is no relation, the value of company is as alike as company.
- **Constants:** a whale differs from its group by 0.40 m²/s² per axis, changes by 0.10 between windows, the group varies by 0.25. They set the weights only.
- **Units:** whole encounters, runs of dates at most two apart. 4,000 draws, 95%, widened by the rule of #2716 and #2969. The strangers are worth 21 equal encounters, company 13 ([output](count-years.txt)).

| Planned verdict | Rule |
| --- | --- |
| **HABIT** | strangers of other years at the same hour: the widened interval is above 0 |
| **NOT THE MAIN CAUSE** | its upper end is below half of the value of company, and company less strangers is above 0 |
| **UNDECIDED** | all else |

## Tried on made whales first

200 worlds each, the real recordings, places and errors ([output](worlds-years.txt)). The habit is a fixed way and a daily round, the same in all years. The rest of the common way belongs to the encounter and the recording.

| Share of the habit in the common way | "HABIT" | "NOT THE MAIN CAUSE" | "UNDECIDED" |
| ---: | ---: | ---: | ---: |
| none | 0% | 100% | 0% |
| a quarter | 60% | 36% | 5% |
| a half | 98% | 2% | 0% |
| all | 100% | 0% | 0% |

## Beside it, without a vote

The same hour within one year, 3 to 30 days away. The same hour, dates within 30 days in any year. Any hour. The same phase of the main tide (12.4206 h) in other years. A random north for each recorder, 999 times. Company without its heaviest encounter.

**What it cannot say.** A habit that lasts for some weeks or one season would escape the vote. "Not the main cause" speaks of one place. And no verdict tells what does make the common way.

Whatever comes out is published.
