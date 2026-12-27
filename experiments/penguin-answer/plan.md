# Plan: does a penguin group that answers a played call then come?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 24 December 2026 · written before any answer was set against any approach

## Question

A boat plays the call of a penguin to African penguins resting or travelling at sea. Some groups call back. Some swim towards the boat. **Once a group has answered, is it more likely to come next than a group that has heard the same kind of call and is still silent?**

Why ask penguins? The project wants to know whether a sound tells what another whale does next. With whales nobody chooses the first call, so it may merely echo what the listeners were about to do. Here the experimenter chose it. The result is a yardstick and says nothing about whales by itself.

## Closest results

- **Thiebault, Huetz, Aubin, Pichegru, Carpenter-Kling, McInnes and Charrier 2026**, [Contact and recruit](https://doi.org/10.12688/openreseurope.24618.1), not yet peer reviewed. The field work and all numbers are theirs. They show that calls draw answers (76 of 139 groups) and approaches (23 of 139), and the control sound almost none (5 and 0). They model lifting the head, calling and approaching **each alone**. Their Figure 2 stacks the combinations as coloured bars. So the raw overlap is published as a picture, but I found no sentence and no test on whether answering goes with coming, or on which came first. They report that approaches start later on average.
- [T-2755](https://github.com/DenisSergeevitch/whales2human/pull/2755): the neighbour that answers a goose usually flies with it (22 of 28, against 5 of 32 silent ones). In log odds that is 3.0. It is the yardstick here. Its table had no times. This one has.
- No page or PR here uses penguins (searched 24 December 2026).

## What separates the explanations

| Explanation | What it predicts | Check |
| --- | --- | --- |
| The answer foretells the approach | Comers had answered *before* they set off, more often than the groups still waiting at that second | **the planned test** |
| Calling is something birds do on the way | Answers begin after the approach | such answers do not count in the test; counted separately |
| Near, big or searching groups do both | No link once these are equal | distance, size, activity, kind of call and calls before are held equal |
| Some groups are simply more alert | Lifting the head foretells the approach as well as the answer does | head in place of the answer; head held equal |

**Alertness cannot be excluded by this table.** See the trials below: hidden alertness gives a yes. Head lifting is only a rough sign of it. So a yes means "the answer foretells", never "the answer decides" or "the answer is a message". If the link falls to p of .05 or more with head lifting held equal, I will say so next to the verdict.

**The control sound cannot help.** No group came to it, so the link cannot be compared between call and control.

**The mirror in time is weak.** 73 of 76 answers begin within 10 s, so few answers are left to follow an approach. In the made-up trials the mirror never said yes, not even with strong hidden alertness. It is reported but proves nothing.

**The unit is the group.** Times belong to the first bird that called and the first that swam. In a group these may be two birds. Only the 15 single birds are free of this: too few to test, counted without a vote.

## Data

[Zenodo 21376649](https://doi.org/10.5281/zenodo.21376649), CC BY 4.0. `Data02_AfricanPenguins_playbacks_data.csv`, SHA-256 in `penguin.py`, checked at every run. False Bay, South Africa, June 2022.

| | Groups | Dates | Answered | Came | Lifted heads | Had called in the minute before |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Call played | **139** | 12 | 76 | **23**, on 11 dates | 55 | 13 |
| Control played | 139 | 12 | 5 | 0 | 13 | 8 |

Nothing is excluded and no time is missing. The condition of the claim, a group that answered, holds for 55% of the groups.

**What I have seen:** the paper's text and supplement, the counts above, the shares by activity and kind of call, and the list of answer times, approach times and head times, *each sorted on its own*. From published totals one can also work out that at most 14 silent groups came (90 reacted in any way, 76 answered). I have not looked at the numbers in Figure 2 and not joined the two columns.

## The test

1. Records: the 139 groups that heard a call. Clock: seconds since the sound began, followed for 60 s.
2. For each of the 23 approaches take all groups that had not come before that second. Ask of each: had it answered **at least 1 s earlier**? (Approach times are noted in whole seconds, answers in tenths.)
3. Held equal, inside each such comparison: kind of call (3), activity (3), log of group size, log of distance, any call in the minute before. This is a Cox model with a soft limit (ridge 1) on these seven weights, each scaled to spread 1.
4. **Link**: how many times likelier the next approach is after an answer, as a logarithm, on a grid from −4 to 8 in steps of 0.1.
5. **p**: excess of answered comers summed by date, all 4,096 ways of signs for 12 dates, two-sided. **Range**: links not refused at 5% in the same way.
6. **Forecast**: of the groups that have not come by 5 s, who comes later? Each date is forecast from the other 11 by a straight line on the seven things above, with and without "answered by 5 s". Given as squared error taken off, the score used for whales and geese.

Wind is not in the table. The authors went out only below 10 knots.

## Decision

| Verdict | Rule |
| --- | --- |
| **Yes** | link above 0 and p < .05 |
| **No** | not yes, and a link of 1.5 (half the geese's) is refused from above at p < .05 |
| **Undecided** | anything else |

One test, one vote. "On dates never seen" is claimed only if the forecast takes error off (above 0); otherwise the page says that it did not.

Rows without a vote, all reported: the four counts; which came first; the mirror; answers at least 0 or 3 s earlier; nothing held equal; head in place of the answer; head held equal; groups silent before; groups of two or more; single birds; each kind of call; each activity; call played first or second; each date; each date left out; answers shuffled among groups of the same date.

## Can the rule work? Made-up groups

Dates, groups and both lists of times are real. Who answered and who came is drawn anew, with the published shares by activity and kind of call. 1,000 tries a row, [output](trial.txt).

| Made-up penguins | Yes | No | Undecided | Forecast better |
| --- | ---: | ---: | ---: | ---: |
| No link | 2% | 57% | 41% | 24% |
| No link, days differ | 4% | 34% | 61% | 36% |
| No link, near groups do both | 2% | 49% | 48% | 21% |
| No link, approach times 2 s off | 2% | 52% | 46% | 24% |
| **Artefact:** slight hidden alertness (0.5) | 6% | 41% | 53% | 28% |
| **Artefact:** middling hidden alertness (1) | **34%** | 10% | 57% | 62% |
| **Artefact:** strong hidden alertness (2) | **95%** | 0% | 5% | 98% |
| Link 1.0 | 42% | 5% | 54% | 46% |
| **Link 1.5, half the geese's** | **74%** | 0% | 26% | 58% |
| Link 1.5, days differ | 70% | 0% | 30% | 73% |
| Link 2.0 | 92% | 0% | 8% | 71% |
| Link 3.0, as the geese | 100% | 0% | 0% | 83% |

A link half as strong as the geese's is found in about seven of ten tries, less than the usual 80%. A weaker one is mostly missed. The forecast row is noisy: only 15 groups come after 5 s.

## Replay

```sh
python3 -I penguin.py Data02_AfricanPenguins_playbacks_data.csv count
python3 -I penguin.py Data02_AfricanPenguins_playbacks_data.csv trial 1000
python3 -I penguin.py Data02_AfricanPenguins_playbacks_data.csv score
```

Needs numpy.
