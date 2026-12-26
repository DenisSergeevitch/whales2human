# Plan: do two companions off Norway leave the surface within two minutes of each other?

Written on 2026-12-23 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Four companions in the Gulf of California left the surface within one minute of each other hardly more often than by chance, but within two minutes twice as often: 55 against 28 ([T-1565](https://github.com/DenisSergeevitch/whales2human/pull/1565)). Two minutes was not the rule there. The open track asks for another close group, with two minutes fixed beforehand. This is that test.

**Data.** Wensveen et al. (2025), 3S-2019-OPS, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags): depth once a minute, times in UTC. Link only, no source rows. The program checks the hash.

**Whales.** `sw19_241a` and `sw19_241b`, 29 and 30 August 2019. Of the Norwegian pairs only this one has good evidence of staying close ([distances by @antonakulov](../../theories/failed/norway-pair-separation.md)).

**Rule, from T-1565 except the two minutes.** A departure is the moment a whale leaves 10 m on a dive below 200 m. Counted are departures of 241a from hour 3 after the later tagging, in minutes without sonar. Joint means that one of 241b lies within 120 seconds. For chance the whole record of 241b slides by up to 40 minutes either way, 9,999 times. One-sided.

| Reading | Condition |
| --- | --- |
| **Repeated** | p ≤ .05, and p ≤ .05 also when 241b slides by only 3 to 8 minutes |
| **In step, but no closer than that** | only the first |
| **Not repeated** | otherwise |

The second comparison is there because whales that merely keep the same rhythm would pass the first.

**Can it work?** (`--plan`, no departure compared with a companion's.) From depth once a minute the moment of leaving is found to within 6 seconds in 90% of cases, tried on six Dominica tags. But there are only 17 departures. If a companion due within 15 minutes joins in 20% of cases, the test passes in about 27%, at 50% in about 60%. **So a miss will say little. A pass would count.** The second comparison has its rates in the output.

**Also planned.** Within 60 and 180 seconds. From the first hour on. With the minutes of sonar. The other way round, 241b against 241a. Arrivals at 10 m. Controls: the pairs 244a/245a, 255b/c and 254a/255b, which were 5 to 59 km apart. The list of all lags within ten minutes.

**Seen before writing this, so it is not a blind test.** The field crew wrote "diving synchronously" about this pair. In [T-1351](https://github.com/DenisSergeevitch/whales2human/pull/1351) we found from clicks that the pair hunts at the same time, and T-1357 and T-1362 used the starts and ends of its clicking. Others have used the feeding clicks of these minutes many times. No time between two departures in these depths was looked at.

**Limits known now.** One pair of males on one occasion. No sound is used.
