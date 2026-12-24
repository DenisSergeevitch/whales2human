# T-2325 · A hunting whale is not shown to follow the whale ahead, the one behind or the one that was there first

**Not shown.** Of two whales that swim one ahead of the other, neither takes up the click pace of its companion within three minutes: index **0.00 (-0.06 to +0.06)**, where +1 means that the whale behind takes over the whole pace of the one ahead, and -1 the reverse. Taking over 15% would give 0.11. **The planned weighting excludes that, equal weight for every day does not** ([both ways](#every-day-alike)). 745 pairs on 123 days. Two whales that follow each other equally would give 0 too.

They do not repeat each other's dives either. On three seasons the index is **+0.06 (-0.12 to +0.37)**, and copying of half would give 0.45.

A whale that starts to click later does not clearly take up the pace of the one already heard: **+0.03 (-0.05 to +0.08)**, 1,020 pairs. 15% would give 0.15. That too is excluded under the planned weighting only.

Owner @abarsegov, with a Claude Code agent. [#2325](https://github.com/DenisSergeevitch/whales2human/pull/2325). The comparison is the idea of @Anarh2404 in [#2295](https://github.com/DenisSergeevitch/whales2human/pull/2295). Both pace tests were scored once. Of the 296 pair-minutes of the dives 255 had already been scored in #2295. Plans: a [first](../../experiments/leaders/plan.md) and a [second one](../../experiments/leaders/newcomer-plan.md). @siriusfreak recounted both pace tests with an own program and found the same numbers, and @Anarh2404 checked the dives.

![The pace index is 0.00, its interval stays well inside the marks for 15%. The dive index is +0.06, its interval stays inside the marks for half.](../../experiments/leaders/leaders.png)

## Why sort whales by who is ahead

Whales that hunt together [share a pace](../../discoveries/shared-pace.md), a [course](../../discoveries/shared-course.md) and a [depth](../../discoveries/shared-depth.md). So one whale's clicks foretell another even if nobody listens, and every earlier test had to subtract that shared part. Here it drops out by itself. We ask whether A repeats B more than B repeats A, at the same two moments. What both share enters both directions alike.

Sound gives a reason to expect a difference. A sperm whale sends its clicks forward in a narrow beam ([Møhl and others 2003](https://doi.org/10.1121/1.1586258)). In a group that swims one way the whale behind points at the one ahead. So the whale **ahead** hears its companion best.

| If | then | Found |
| --- | --- | --- |
| whales take up the pace they hear | the whale ahead follows, index below 0 | no |
| the place sets the pace and the whale ahead gets there first | the whale behind follows, index above 0 | no |
| both only share the hour | 0 | **yes** |

## Pace

| | Index (95%) | Pairs | Days |
| --- | ---: | ---: | ---: |
| **Planned test, 1 to 3 minutes** | **0.00 (-0.06 to +0.06)** | 745 | 123 |
| Blake Escarpment 2017-2018 | +0.02 (-0.05 to +0.14) | 448 | 19 |
| Five other ADEON sites | -0.08 (-0.18 to +0.04) | 89 | 28 |
| Northeast Channel 2023 | -0.01 (-0.15 to +0.12) | 96 | 38 |
| Northeast Channel 2024 to 2025 | -0.01 (-0.20 to +0.17) | 54 | 22 |
| Inside the Gulf of Maine | +0.03 (-0.15 to +0.24) | 58 | 16 |
| Without the heaviest day, 20% of the weight | +0.01 (-0.06 to +0.07) | 492 | 122 |
| Every day alike, days added up | 0.00 (-0.12 to +0.12) | 745 | 123 |
| Every day alike, mean of the daily indices | -0.03 (-0.13 to +0.06) | 745 | 123 |
| 4 to 6 minutes, decides nothing | -0.07 (-0.21 to +0.07) | 325 | 53 |

**Could it have been seen?** We let the whale "ahead" take over a part of its companion's pace, with front labels drawn at random and one in seven of them wrong. 15% was found in 95% of tries, 10% in 66%, 5% in 24%.

**How sure is "ahead"?** Two random halves of the whales near in time give the same front whale in 95% of pairs at Blake Escarpment and in 73 to 84% in the Gulf of Maine ([output](../../experiments/leaders/labels.txt)). No pace is used for it.

**Trying to break it**, [all after the score](../../experiments/leaders/after.txt). Whales farther ahead, a clearer course, other limits, single lags from half a minute to four, the pace less the whale's own mean, ranks: 21 variants between -0.11 and +0.05, and every interval holds 0. The largest is four minutes, -0.11 (-0.25 to +0.01). With the development tables, 1,883 pairs on 228 days, the index is +0.01 (-0.03 to +0.05).

**A trap on the way.** Our first version compared the first half of a recording with the second and gave -0.11 (-0.17 to -0.04): the whale ahead seemed to follow. But the whale ahead swims away and fades, so its second half ends sooner. With all four values taken at the same moments nothing was left. Anyone who compares halves of tracks should check this.

## The newcomer

A whale that joins others could learn from their clicks how the hunt goes. So we sorted the same pairs by who was heard first, at least two minutes earlier, and asked whether the newcomer moves to the pace of the first. A newcomer may change its pace in its first minutes whoever is there, so we subtract what partners of other days give (+0.02).

| 1 to 3 minutes | Index less chance (95%) | Pairs | Days |
| --- | ---: | ---: | ---: |
| Development, before the plan | +0.04 (-0.03 to +0.11) | 852 | 116 |
| **Planned test** | **+0.03 (-0.05 to +0.08)** | 1,020 | 128 |
| Without the heaviest day, 27% of the weight | 0.00 (-0.07 to +0.07) | 640 | 127 |
| Test, every newcomer alike | +0.02 (-0.04 to +0.07) | 1,020 | 128 |
| Test, every day alike, days added up | +0.05 (-0.08 to +0.17) | 1,020 | 128 |
| Test, every day alike, mean of the daily indices | +0.11 (0.02 to 0.19) | 1,020 | 128 |

By the rule: **not shown, 15% excluded** under the planned weighting. Many pairs come from a few days with big companies, and if every day counts alike 15% stays possible ([below](#every-day-alike)). Everything leans a little to the plus side: all 1,872 pairs together give +0.03 (-0.02 to +0.07) ([output](../../experiments/leaders/newcomer-after.txt)).

**Two subsets point the other way.** At the other ADEON sites it is +0.11 (0.02 to 0.25), p .008, from 60 pairs ([output](../../experiments/leaders/newcomer-test.txt)), and in recordings with five whales or more +0.07 (0.02 to 0.15), p .010, if every recording counts alike. They are two of several subsets and decide nothing. In the development data the second one was +0.02 (-0.09 to +0.14).

Even a clear plus would not mean listening. A whale on its way down may reach the pace of the hour only when it hunts, and the first whale is there already.

## Every day alike

Added in review, after the score, for both tests ([program](../../experiments/leaders/alike.py), [output](../../experiments/leaders/alike.txt)). There are two ways to let every day count the same. Either each day's two sums are averaged and then added over the days, or each day gets an index of its own and these are averaged. The second way lets a day with one pair speak as loudly as a day with a hundred. We had given one way for each test under the same name, without saying so and without an interval for the first.

| | Days added up | Mean of the daily indices | 15% would give |
| --- | ---: | ---: | ---: |
| Whale ahead and whale behind | 0.00 (-0.12 to +0.12) | -0.03 (-0.13 to +0.06) | 0.10 |
| Newcomer, less chance | +0.05 (-0.08 to +0.17) | **+0.11 (0.02 to 0.19)** | about 0.15 |

So with equal days taking over 15% stays possible in both tests. One of the four values is above 0, and it leans to following. It is a reading found after the score, one of many, and not a finding. A new test of newcomers should fix the weight of a day in its plan.

## Dives

[#2295](https://github.com/DenisSergeevitch/whales2human/pull/2295) asked whether the whale behind copies the last move up or down of the whale ahead. Two seasons gave +0.08 (-0.12 to +0.50), undetermined, because copying of half stayed possible. 2018-2019 was missing, as we had never published its bearings.

We ran their program unchanged with that season added. **This is no new test for most of it:** 255 of the 296 pair-minutes are the ones scored in #2295.

| | Index (95%) | Pair-minutes | Station-days |
| --- | ---: | ---: | ---: |
| 2018-2019 alone | -0.07 (-0.59 to +0.61) | 41 | 7 |
| **Three seasons, their rule** | **+0.06 (-0.12 to +0.37)** | 296 | 20 |

By their rule this now reads **not shown, copying of half is excluded**. Three days hold two thirds of the weight, all at Blake Escarpment.

## What it does not show

- **That whales ignore each other.** Two whales that follow each other equally give 0. If they followed what they hear, the beam would make it unequal, but we did not measure the beam. For the past of the whale itself against that of another see [#2150](https://github.com/DenisSergeevitch/whales2human/pull/2150).
- **Anything about codas**, turns, or answers later than a few minutes.
- "Ahead" is meant along the course of the group. A single whale can point elsewhere, and dives are steep.
- All recordings were used before for other questions about pace or depth. Who is ahead and who came first was new.

## What would settle more

Tags on two whales of one group: they give the heading of each and the level at which one hears the other. The question is then whether pace follows level.
