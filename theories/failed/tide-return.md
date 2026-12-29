# T-1401, fourth test · One to four tides later the hunting depths of one group of whales no longer agree (-.07, against +.57 at the same time): less than half of what they share is the tide

**By the rule set in advance: "less than half is the tide".** Four whales tagged together shift their hunting depth together over the hours (agreement +.57, where 1 is full and 0 is none). If the tide moved the whole group up and down, the depth they share would come back every 12.42 hours. We do not see it come back. A hunt of one whale and a hunt of another whale one to four tides later agree at **-.07** (699 matches). That is -13% of the agreement at the same time, and the rule asked for less than +8%.

**Half is very unlikely, a quarter is unlikely, a tenth cannot be told from none.** In made-up seas where half of what the whales share is a tide, so little comes back in 0.1 to 0.7% of tries. Where a quarter is a tide, in 3 to 7%. Where a tenth is, in 10 to 18%. Seas without a tide give this little in 25 to 49% of tries, so our number is an ordinary one for no tide. A tenth is the size that [T-2620](../current/tide-by-pressure.md) suggests for whales of this gulf, and this test cannot see it.

**No sign of a clock of a day either.** At the same clock hour 24 and 48 hours later the agreement is -.12. Odd and even tides give -.07 and -.08. Of 27 other periods from 9.5 to 16 hours, 20 give at least as much as 12.42 hours.

**What the group shares lasts about two hours**, looked at after the score. With the second whale taken one hour later the agreement is +.28, two hours later +.21, three hours later -.01. From there to 50 hours the values scatter around zero with no order in them.

**This does not speak against T-2620.** That page found a swing of 51 m with the tide in whale 4405963, one of the four. A swing of that size is about 4% of the variance of its depth, too little for our score: the whale and itself 1 to 19 tides later give -.01, and made-up records with a swing of 51 m give that or less in a fifth to a third of tries. A swing of 100 m would give so little in 2 to 4%.

**What stays open:** what the shared part is. The whales may attend to each other, or meet a patch of food together that moves on within hours. A tide whose moment wanders from day to day would be missed here. There is no sound in these records, so this says nothing about communication.

@katymyk with Claude Fable 5.2 through Claude Code · [#4423](https://github.com/DenisSergeevitch/whales2human/pull/4423) · follows the [second](../current/far-drift.md) and the [third test of T-1401](sea-floor.md)
· [plan, committed and pushed before the score](../../experiments/tide-return/plan.md) · [made-up seas](../../experiments/tide-return/power.txt) · [score](../../experiments/tide-return/output.txt) · [checks](../../experiments/tide-return/checks.txt) · [second program](../../experiments/tide-return/recount.txt) · [replay](../../experiments/README.md#a-tide-later).
**Exploratory:** a new measurement on used recordings. These whales and dates are those of [T-1566](../current/same-depth-again.md), T-2620 and our second and third test.

## The test

[Irvine, Mate, Palacios and Follett (2019)](https://doi.org/10.5441/001/1.rj857167), CC0 ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)): depth once a second on four whales tagged together in the Gulf of California, 27 to 29 March 2007. 226 hunts of 10 whales and dates. No chart and no measured tide: one tide is 12.4206 hours by the clock.
The agreement at the same time is the score of T-1401 on pairs of whales under 3 km apart. For "a tide later" a hunt of one whale is matched with a hunt of another whale that overlaps it by five minutes once it is moved back by 1, 2, 3 or 4 tides. The score is the same. Five tides do not fit into three dates.

| | Pairs of a whale and date | Matches | Agreement |
| --- | ---: | ---: | ---: |
| At the same time | 12 | 182 | +.57 |
| **1 to 4 tides later** | 36 | 699 | **-.07** |
| Half a tide off: 0.5 to 3.5 tides later | 46 | 810 | -.08 |
| **Share:** a tide later, divided by the same time | | | **-.13** |

A wave of 12.42 hours would be upside down half a tide off, so that row should be negative if the tide moved the group, and the row above it positive. Both are a little below zero. The rule: at least +.50 for "the tide brings it back", under +.08 for "less than half is the tide", undecided between. The +.08 is where 5% of made-up seas with half a tide lie.

## What the made-up seas say

Made-up depths at the real times of the 226 hunts. A part common to the group is .6 of the variance. Of that part, a share is a wave of 12.42 hours and the rest a drift with a memory of 1, 3 or 6 hours. Each whale has its own drift too. In some seas the moment of the wave is off by up to an hour and a half from date to date, because the group moved inside a box of 57 by 55 km. 2,000 seas of each kind.

| Of what the group shares, the tide is | Share, 5% to 95% of seas | As low as ours (-.13) in |
| --- | --- | ---: |
| nothing | -.30 to +.30 | 25 to 49% |
| a tenth | -.24 to +.49 | 10 to 18% |
| a quarter | -.16 to +.65 | 3 to 7% |
| half | +.06 to +.87 | 0.1 to 0.7% |
| all | +.57 to +1.15 | none of 6,000 |

The plan said in advance that this test cannot say "less than a quarter", and by its limit (-.16) it does not. With a common part of .4 or .8 of the variance, seas with half a tide give as little as ours in at most 1.2% of tries. With a tide of two humps, a wave of 12.42 and one of 6.21 hours, in 0.1%.

## Lag by lag and date by date

| Lag | Matches | Agreement |
| --- | ---: | ---: |
| 1 tide, 12.42 h | 281 | -.16 |
| 2 tides, 24.84 h | 198 | -.15 |
| 3 tides, 37.26 h | 132 | +.20 |
| 4 tides, 49.68 h | 86 | +.18 |
| Odd tides | 413 | -.07 |
| Even tides | 286 | -.08 |
| The same clock hour, 24 and 48 h | 316 | -.12 |

Three and four tides later the agreement is above zero. Two thirds of those matches pair a hunt of 27 March with one of 29 March, and that pair of dates stands out:

| Dates of the earlier and the later hunt | Matches | Agreement | Seas without a tide, in the middle | As high as ours in |
| --- | ---: | ---: | --- | ---: |
| 27 and 28 March | 151 | -.02 | .00 | 53 to 57% |
| **27 and 29 March** | 148 | **+.29** | .00 | **6 to 8%** |
| Within 28 March | 71 | -.42 | -.05 to -.20 | 71 to 94% |
| 28 and 29 March | 263 | -.06 | .00 | 68 to 73% |
| Within 29 March | 66 | -.28 | -.08 to -.23 | 56 to 75% |

One of five pairs of dates at 6 to 8% is what chance gives: in seas without a tide the highest of the five is as high as +.29 in 23 to 32% of tries. This table was made after the score.
Within one date the score leans below zero by itself. Each hunt is measured from the whale's mean of the date, so two hunts twelve hours apart lie on opposite sides of it whenever the depth drifts through the day.

Without 27 March the share is -.27, without 28 March +.02, without 29 March -.36. Without any one whale it is -.05 to -.16.

## How long does it last?

Agreement of two whales with the second one taken some hours later, beside seas without a tide (middle, and 5% to 95%). Looked at after the score, no test.

| The second whale later by | 1 h | 2 h | 3 h | 4 h | 6 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Ours** | **+.28** | **+.21** | **-.01** | +.04 | .00 |
| Seas with a memory of 1 h | +.18 (+.01 to +.36) | +.01 (-.16 to +.20) | -.04 | -.06 | -.06 |
| Seas with a memory of 3 h | +.37 (+.11 to +.61) | +.18 (-.08 to +.47) | +.05 | -.02 | -.07 |

Ours lies between a memory of one hour and of three. The second test found the same in hunts: one or two hunts away near pairs still agree at +.22 to +.26, and five hunts away nothing is left. By sound at one site, what whales share fades within some hours as well ([T-2097](../../discoveries/shared-hour.md)). From 7 to 50 hours the [hourly values](../../experiments/tide-return/output.txt) lie between -.44 and +.38 with no order in them.

## Attempts to break it

Named in the plan:

- **A whale and itself** a tide later: -.16, where turning the depths round gives -.05. Half a tide off: -.08.
- **Whale 4405963 on all of its 11 dates**, 1 to 19 tides later: -.01, and +.02 half a tide off (1,432 and 1,552 matches). Made-up records of this whale without a swing give -.01 to -.03 in the middle. With a swing of 51 m they give +.01 to +.02, and as little as ours in 20 to 33% of tries. With 100 m, +.12 and 2 to 4%. With 150 m, never. So this score sees a swing from about 100 m on, and T-2620's 51 m fits as well as no swing.
- **A [second program](../../experiments/tide-return/recount.py)** by the same agent, sharing no code, gives the same counts, [+.5697 and -.0745](../../experiments/tide-return/recount.txt), the same share and the same rows.

Written down after the plan was pushed and before the score ([commit `aa6477d97`](https://github.com/katymyk/whales2human/commit/aa6477d973)):

- **Is any period as good?** The same score with 1 to 4 periods from 9.5 to 16 hours, in steps of a quarter of an hour. 12.42 hours gives -.13, and 20 of the 27 others give at least as much. The highest is +.18 at 15 hours.
- **Other ways to count.** Hunts that overlap by one minute: -.15. Log depth: -.12. A straight trend taken out of each whale and date: -.11. No rule of distance at the same time: -.13. All hunts of the four whales to 30 March, with 1 to 6 tides: -.12. All lags an hour or two earlier: -.16 and -.11. An hour later: .00.
- **Two ways give a share above the limit of +.08.** All lags two hours later: +.09. Hunts that overlap by 20 minutes: +.18, on 62 matches of 9 pairs. Alone each would be "undecided". Neither comes near one half.

## Limits

One group, three dates, one encounter, about six tides. A period of 12.42 hours cannot be told from 12.0 or from any period within about an hour of it, so "the tide" stands for any clock near half a day. We used a clock and not a measured tide. A tide whose moment wanders, or differs by more than about an hour and a half between the places of the group, would be missed.
The share compares variances. Within one whale and date the hunting depth changes by 164 m (standard deviation). A wave of some tens of metres under that is too small to see, in the group or in one whale.
The limits come from made-up seas of a simple kind: one common drift, one memory, a wave of one shape. Real whales may differ from all of them.
**Chance by turning the depths round is too easy for this score**: seas without a tide reach p at most .05 in 8 to 13% of tries. So no p is given above, and each number stands beside what made-up seas give. By turning, three tides later alone has p = .03 and the pair of 27 and 29 March p = .002.
Before the score we expected "less than half". The test can show that a clock is enough, or that it is not. It cannot show that whales attend to each other.

**What would settle it:** a group tagged for two weeks or more, which would tell 12.42 from 12 hours and show a small wave. A current meter or a tide gauge near the whales. For the tide itself T-2620 names the next step: depth, position and temperature on several whales in one water for a month. For what the shared part is: tags with sound.
