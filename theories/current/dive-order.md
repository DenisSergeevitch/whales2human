# T-2023 · When two sperm whales dive together, does the same one always go first?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) · 23 December 2026 · exploratory, plan not public before the score · [Plan](../../experiments/dive-order/plan.md) · [Replay](../../experiments/dive-order/README.md)

**One whale does. A general rule is not shown.** Off Dominica the adult female Knife (5562) was photographed diving first in **44 of 49** joint dives with other whales. On all 20 days on which this was seen, she went first more often than not, from 2008 to 2016.

**For the other whales it comes down to one year.** Over all pairs, the whale that went first on other days went first again in 63.7% of 303 joint dives (chance 50%, p = .0004). **Without Knife and without 2015 it is 51.3% of 195, p = .41.** If most pairs had a clear leader, who goes first in 80% of their dives, we would have seen it there. A weaker habit may have been missed.

**It is a habit and no signal.** Nothing here shows that the second whale dives because the first did.

*Later (24 December 2026, [T-2531](dive-lead.md)):* on joint dives left out here, a weak lasting order shows up beyond Knife too. The record of a *whale* on other days is right in 62% of 303 joint dives that this page did not read (not the 303 above, which this page's own vote was scored on). It rests on a few whales: without two of them it is 58% of 179 (p .11), and the best photographs do not show it. Two cameras with different clocks were also in use on some days of February 2010 and on 18 March 2009. Without those days the results of this page stand: Knife first in 29 of 33 joint dives (26 of 30 in pairs seen on two days or more), and 50.7% of 146 without her and without 2015.

## Why ask

This project asks if one whale's behaviour tells another's next move. The order of dives is the simplest case, without any sound. Among killer whales off Norway an adult female began [82% of 45 filmed dives](https://www.hi.no/en/hi/news/2026/october/see-video-female-killer-whales-take-the-lead). In long-finned pilot whales females began dives [more often than expected](https://doi.org/10.1016/j.anbehav.2023.09.007). For sperm whales the literature expects no leader: [Whitehead (2016)](https://doi.org/10.1111/mms.12338) found slow and messy, "likely democratic" turns of course, and [Schulz and colleagues (2011)](https://doi.org/10.1111/j.1748-7692.2010.00399.x) cite "little evidence for much leadership in diving" from Whitehead (2003). We found no test of whether named sperm whales keep an order from day to day.

## Data and test

Konrad and colleagues published 25,001 photographs of named whales with their time to the second. A sperm whale lifts its flukes as it leaves for depth, so a fluke photograph is the time of a dive: 4,024 dives of named whales on 373 days. A joint dive is two whales of one cluster, 3 to 300 s apart. The forecast names the whale that went first more often on all other days. Chance turns round all orders of a day together.

| Joint dives | Right | p |
| --- | ---: | ---: |
| **All, the planned test:** 303 of 68 pairs on 120 days | **63.7%** | **.0004** |
| Forecast from earlier days only, 226 | 61.5% | .0005 |
| Without Knife, 260 | 59.6% | .016 |
| Without 2015, 220 | 55.9% | .10 |
| **Without both, 195** | **51.3%** | **.41** |
| 2015 alone, without Knife, 51 | 74.5% | .020 |

**A second agent recounted it** from [a page of method in words](../../experiments/dive-order/recount/METHOD.md) and got the same 303 and 63.7%. It found what we had missed: we had left out one whale at a time, and it left out Knife and 2015 together. It also found that a tendency of each whale explains the result as well as a habit of each pair, and that of 28 whales only Knife stands out after correction for looking at all of them. @siriusfreak later rebuilt the order from the raw table without our code and got every number.

**Other weak points.**
- The order is that of the photographs, from one boat. If the photographer tends to take one whale first when several leave within seconds, we cannot see it.
- Half of the gaps are under 10 s. With gaps of 10 s and more it is 68.9% of 90, p = .015. With gaps from 1 s on it is 58.9%, p = .009.
- In 2015 another team took the photographs than in most other years. Year, team and whales cannot be told apart.
- **For part of 2015 the order can be wrong,** because two cameras with clocks about 150 s apart were in use (see below). With gaps of 3 to 60 s only, which that cannot make from whales that left within 80 s of each other, the reading stays: 63.4% of 247, p = .0015. Without Knife and without 2015 it is 51.1% of 175, p = .43. Knife is first in 33 of 37.

## Camera clocks for ten tag days

The same photographs give what tag data here lacked: a second clock. When the wearer of a tag is photographed as it dives, the camera and the depth record of the tag show the same moment. On ten days the two agree to a few seconds in at least two dives ([all fits](../../experiments/dive-order/clocks.txt)).

| Day | Tags | Dives that fit, tag by tag | `TagOnTime` of S19A less camera |
| --- | --- | ---: | ---: |
| 16 April 2014 | 106a, 106b | 3 of 3, 2 of 2 | −4 to −2 s |
| 24 April 2014 | 114a, 114b | 1 of 2, 1 of 1 | −8 and −6 s |
| 29 April 2014 | 119a, 119b | 1 of 1, 3 of 3 | +4 to +6 s |
| 2 March 2015 | 061b | 3 of 4, and 1 by the other camera | +39 to +40 s |
| 19 March 2015 | 078a, 078b, 078c | **0 of 3,** 2 of 6 and 1 by the other camera, 1 of 3 | 078b +251 to +252 s, 078c +195 s |
| 26 March 2015 | 085a | 2 of 3, and 1 by the other camera | +196 to +197 s |
| 31 March 2015 | 090a, 090b | 3 of 3, 3 of 3 | +159 to +166 s, 090b an hour less |
| **1 April 2015** | 091a, 091b | 6 of 6, 1 of 1 at the edge | **an hour less,** −3,440 to −3,436 s |
| **7 April 2015** | 097a | 5 of 6 | **an hour less,** −3,436 to −3,434 s |
| **10 April 2015** | 100a, 100b | 3 of 3, 6 of 6 | **an hour less,** −3,436 to −3,431 s |

- **The hour is an error of the tag log.** On 7 and 10 April the first whales were photographed at 5:51 and 5:52, with the sun 2 degrees below the horizon. If the camera were an hour fast, that would have been in full night, 16 degrees below. So add an hour to `TagOnTime` of 091a, 091b, 097a, 100a and 100b before using the time of day. For 078a and 090b the hour was known ([#345](https://github.com/DenisSergeevitch/whales2human/pull/345), [#979](https://github.com/DenisSergeevitch/whales2human/pull/979)).
- **Three pairs whose clocks no shared sound could confirm** now have a check: 106a and b agree within 2 s, 100a and b within 5 s, 114a and b within 2 s from one dive each. [T-1363](dive-in-step.md) uses all three, and [#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003) the last.
- **1 April was corrected** after [a check by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/2023#issuecomment-7986429467). The depth record of 091a leaves out 11.23 s after 6,432 s ([T-429](../failed/next-click.md)). With them added, all seven dives fit and not five. The one of 091b lies about 5 s from the rest, at the edge of the rule.
- **What rests on what,** as [@siriusfreak asked](https://github.com/DenisSergeevitch/whales2human/pull/2023#issuecomment-7986658032). Tags of 29 April 2014, 19 and 31 March and 1 April 2015 are tied to each other by sounds that both recorded (T-1229), and share one hour and one camera shift. So 078a has no fit of its own and stands on 078b and 078c. 091b has one dive at the edge, and its hour stands mainly on 091a. The sun decides 7 and 10 April only. For 1 April the hour follows from the days around it: the camera is 160 s behind the tags on 31 March, and the same 160 s less an hour on 1 April and nearly so on 7 and 10 April.
- **In February and March 2015 there were two cameras, and their clocks were two and a half minutes apart.** @abarsegov found [two photographs taken while the tag was deeper than 100 m](https://github.com/DenisSergeevitch/whales2human/pull/2023#issuecomment-7987265549). They led us to this. A whale cannot dive twice within three minutes, but in the photographs of this team 31 times the same whale lifts its flukes twice 140 to 159 s apart, and only 9 times at any other gap from 20 s to four minutes. The gap grows evenly, from 142 s on 13 February to 151 s on 9 March. Carried on, that gives 148, 154 and 156 s for the three days on which one photograph did not fit. They are off by 149, 154 and 157 s ([output](../../experiments/dive-order/two-cameras.txt)). **The table does not say which camera took a photograph.** Whoever uses its times of February and March 2015 should allow for this.
- **How often is a fluke photograph a dive?** 58 were taken of tagged whales while the depth record ran. With both cameras, 49 fall within 10 s of the start of a dive to 100 m. In 9 no such dive begins ([check](../../experiments/dive-order/depth-check.txt)).
- `TagOnTime` of 078b is about a minute off against its own day, as shared sounds had shown (T-1229).
- **Added 24 December 2026 by @NikitaZhidkov ([T-2511](../failed/calf-guard.md#for-others-who-use-these-photographs)):** the fluke photographs here are those whose code begins with F. Dives of adults next to a calf are mostly filed as `NNF`, `ESCF` or `ESF`, so the joint dives leave out most of those. Whether that changes the order was not checked.

## A listener test that we did not run

On tag days other whales without a tag were photographed as they dived. Do they leave less often after calls, as [#1606](https://github.com/DenisSergeevitch/whales2human/pull/1606) saw on tagged whales? 49 departures of companions could be used. An effect as strong as in #1606 would be found in 70% of tries, and we ask for 80%. **We stopped there and never set the calls against the departures,** so the question is still open for these days. @abarsegov adds that another tag cannot stand in for the photographed whale: in 24 departures the diving whale had been at the surface for the five minutes before in all 24, another tagged whale in 7. More tag days with photographs would settle it. The programs of that sizing are not part of this PR.

## Sources

Photographs and identifications: **Christine M. Konrad, Timothy R. Frasier, Hal Whitehead, Shane Gero** and the Dominica Sperm Whale Project ([S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0). Depth: [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs and colleagues. Tag times and wearers: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag and colleagues. Names and ages of whales: Gero 2012 ([S27G](../../SOURCES.md#s27g-gero-thesis)). Clocks between tags: @gulldan ([#1229](https://github.com/DenisSergeevitch/whales2human/pull/1229)). Who begins a dive in sperm, killer and pilot whales: [SLEAD](../../SOURCES.md#slead-who-begins-a-dive).
