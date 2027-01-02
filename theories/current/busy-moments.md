# T-5723 · Do shared busy moments carry a part of the joining? The control that said so cannot tell
2 January 2027 · @rashevskiivv with Claude Code (Claude Opus 5.6) · [#5723](https://github.com/DenisSergeevitch/whales2human/pull/5723) · [plan, public before the score](../../experiments/busy-moments/plan.md) · [output](../../experiments/busy-moments/output.txt) · [replay](../../experiments/README.md#t-5723-does-the-two-second-control-measure-shared-busy-moments) · an audit of a published control on reused recordings, **no new claim about whales**

**A control leaves 66% of the joining excess in 2014–2016, and our summary read that as the part of shared busy moments. Made-up whales with the same starts close to hers, before and after, and no such moments leave 64 to 65%. In May 2018 it is 36% against 37%. So the control adds nothing to the table of ages. It does not say that the whales react to each other, and it does not exclude shared moments, least of all those shorter than a second.**

**This holds only because others also begin just *after* the wearer.** In 2014–2016 starts of others crowd within half a second on both sides of hers. If the made-up whales get the starts before hers and nothing after, they leave 36% (27 to 46%) and not 66%. So a wearer who joins others while nobody joins her is not enough. Mutual joining, a common trigger or a shared moment of under a second would all put starts on both sides. In May 2018 few others begin just after her, and made-up whales with and without such starts both fit.

**What this changes.** The [summary on joining](joining-summary.md) said that shared busy moments "carry a good part of it". That sentence is taken back there, with notes on three pages that lean on it. The published numbers are right and stay. @abarsegov, who made the control, had written on his [own page](https://github.com/abarsegov/whales2human/blob/13f97a9e5102095db839a7379ce22770f7001570/experiments/local-cue-results.md) that it "can absorb genuine interactions". The warning got lost on the way.

A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag. When another whale begins a coda, the wearer begins one within a second about twice as often as its own rhythm predicts ([T-737](wearer-join.md)). A **busy moment** would be a few seconds in which both call more for a reason of their own, without minding each other.
## Result
Share of the excess that is left after turning. 5,000 made-up tables in each row with a vote, the range holds 95% of them.

| | Recorded | Same ages, one start moves | Same ages, the rest of the series moves too | Made-up tables that leave as much |
| --- | ---: | ---: | ---: | ---: |
| **2014–2016, blocks of 2 s** | **66.0%** | **64.0% (52.0 to 81.2)** | **65.2% (52.9 to 82.8)** | **39% and 45%** |
| **May 2018, blocks of 2 s** | **36.4%** | **37.0% (23.5 to 55.4)** | **37.1% (23.7 to 56.0)** | **53% and 53%** |
| 2014–2016, blocks of 8 s, near the line | 22.4% | 15.9% (10.1 to 23.4) | 17.6% (11.4 to 25.4) | 4.1% and 10.7% |
| *No vote:* 2014–2016, 2 s, **nothing placed after her start** | 66.0% | 36.0% (26.7 to 46.3) | 36.4% (26.7 to 47.7) | 0 of 1,000 |
| *No vote:* May 2018, 2 s, nothing placed after her start | 36.5% | 30.8% (16.9 to 48.3) | 31.1% (17.5 to 45.7) | 21% and 23% |
| *No vote:* without sw061b, 2 s | 73.1% | 72.2% (54.0 to 107.0) | 72.6% (53.5 to 111.0) | 47% and 48% |
| *No vote:* without sw061b, 8 s | 22.2% | 16.2% (7.3 to 28.2) | 17.8% (8.6 to 31.9) | 14% and 24% |

- **Reading 1, blocks of two seconds: "busy moments not needed",** in both collections. That was nearly known before the score: smoothing the table of ages by hand gives 67% and 38%.
- **"Not needed" is not "excluded".** At two seconds the control calls for busy moments in 2 to 4% of made-up tables, whether or not they hold any.
- **Reading 2, blocks of eight seconds, is undecided.** By the plan it was "not shown", but one of the two ways lay near the line (p .041 and .107). With the turning worked out exactly, as [the review](#after-the-review) made us check, p is .025 and .075, and that falls on the line. It is no sign of busy moments and none against them. Had moments of 8 s made a quarter of the excess, this test would have seen them in 46 to 50% of cases. May 2018 could not show it at all.
- **What the control does show stays.** After turning, 2.7 to 3.2 of 8.7 points are gone in 2014–2016 and 5.7 to 6.9 of 10.0 in 2018. So with all days together a part of the tie is finer than two seconds, and slow busy moments alone do not make it.
## Why the control cannot tell
It cuts time into blocks of two seconds and turns everybody else's starts inside each block. Ties of under two seconds should go and busy moments stay. But a start that lay close to hers, before or after, often lands less than a second before her again. So a tie of under a second survives in part. Nobody had measured how much. [T-4483](min-clock.md) by @alitsvin and [descent coordination](../../experiments/descent-coordination/timing.md) had named this trap for shorter blocks.
## How we asked
Wearer starts stay as recorded. The other whales' starts are turned round each stretch of calling, which cuts every tie to her. Then some are moved next to her starts, until the made-up tables have the recorded excess at every age from 3 s before to 1 s after her start. In one version only the placed start moves, in the other the rest of that series moves with it. The same control then runs on both tables. "Needed" would only have meant that these two models fail, not that busy moments are the reason.
## Trying to break it
1,000 made-up tables each, blocks of two seconds, written down before the score ([output](../../experiments/busy-moments/attack.txt)).

| Changed | Recorded | Made up | Tables that leave as much |
| --- | ---: | ---: | ---: |
| Another seed, 2014–2016 | 65.9% | 64.2 and 64.6% | 41% and 43% |
| Another seed, May 2018 | 36.4% | 37.2 and 37.0% | 55% and 53% |
| Any start of the stretch is placed, not the nearest, 2014–2016 | 66.0% | 66.2% (53.7 to 84.4) | 51% |
| The same, May 2018 | 36.5% | 38.4% (25.2 to 58.8) | 60% |
| **Nothing placed after her start, 2014–2016** | **66.0%** | **36.0 and 36.4%** | **0 of 1,000** |
| Chances from half 1 of the dates, judged on half 2 | 61.7% | 79.3 and 76.9% | 96% and 93% |
| Chances from half 2 of the dates, judged on half 1 | 89.3% | 60.7 and 60.5% | 3.3% and 5.7% |

- **Blocks that begin at other times.** With eight offsets the recorded share runs from 63.1 to 69.1% in 2014–2016 and from 30.5 to 42.2% in May 2018, inside the range of the made-up tables.
- **The two halves of the dates differ,** 61.7 and 89.3%, and chances taken from one do not fit the other. The ages differ too: 0.5 to 1 s before her start the excess is 6.8 points in one half and 0.9 in the other. [With its own ages](#after-the-review) each half is met. This check has no vote and is no reading.
- **Second program.** Written from the plan's text by the same agent, sharing no code. It works the turning out by exact areas: 65.9% recorded, 64.9 and 65.2% made up in 2014–2016, and 36.5% against 37.4 and 37.4% in May ([output](../../experiments/busy-moments/check.txt)).
## After the review
@DenisSergeevitch asked for three things ([plan, written after the score and before these runs](../../experiments/busy-moments/plan.md#after-the-review), [output](../../experiments/busy-moments/turns.txt)).
- **Workers.** Started in another way ("spawn"), the program's workers got no tables and stopped. Now every worker is handed them. Spawn, fork and forkserver print the same on a [small run](../../experiments/busy-moments/small.txt), and the whole planned score with spawn is the same to the last character. So are the extra checks, run again with the repaired program.
- **What "needed" means.** Only that the two models named here fail. Other structure in the timing could make them fail too.
- **Number of turns.** The recorded table had been turned 20,000 times and a made-up one 24 or 12 times for each offset. Turned as few times as a made-up one, 2,000 times over, the recorded table gives reading 1 every time, in both collections. Reading 2 comes out as "not shown" in 62.8% of these draws, "undecided" in 35.4% and "needed" in 1.8%. With exact shares for the first 1,000 made-up tables of each way reading 1 stays (p .37 and .45, May .54 and .51) and reading 2 becomes "undecided" (.025 and .075). By the rule fixed beforehand "undecided" stands. Without sw061b it stays "not shown" (.13 and .22).
- **The halves, with the chances set on their own ages.** 89.3% recorded against 89.5% in one half, 61.7% against 60.2 and 60.9% in the other. So the borrowed chances missed, not the models. In the first half moving one start alone could not meet the ages.
## Limits
- **A joining, a common trigger and a shared moment of under a second give the same table.** Nothing here tells them apart. Faults of the table, such as [a click listed for two whales](double-marks.md), can also put starts on both sides ([T-2357](../failed/answering-alone.md), [#5661](https://github.com/DenisSergeevitch/whales2human/pull/5661)).
- The made-up whales meet the recorded table on average and only from 3 s before to 1 s after her start. A shortage of calls later than that is missing in them. It can hide busy moments in blocks of 8 s.
- All other whales of a tag count as one voice. Annotations, not sound. All 14 dates of 2014–2016 and both of May 2018 were used before. No check of the progress bar.
- **Not done:** the tables with the [faulty rows](../../experiments/s19a-rows/README.md) repaired, the similar shuffle on another table in [T-4476](synchronous-whale-responses.md), and any sound.
## What next
**Find the busy moments by something other than the two starts.** For example by the calls of a third whale told apart by direction, or by movement on the tags, with the sign fixed before the starts are read. Another width of the blocks on these tags will not settle it.

Control and idea of the local turn: @abarsegov ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737)). Joining: @Takexito (T-737). Silences: @YevgeniyMovsesov ([T-865](lead-placebo.md)). Summary: @lemonleks. Recordings of the Dominica Sperm Whale Project, tables by Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)) and Gubnitsky and colleagues ([S04](../../SOURCES.md#s04-may-recordings)), dates from Sharma and colleagues ([S01](../../SOURCES.md#s01-dominica-dialogues)). Counts only.
