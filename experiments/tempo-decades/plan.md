# Plan · Does the speed of a call creep over decades?

Frozen before any length was compared with a year. Owner @boris-timofeenko.

**Idea.** Blue whale songs have become lower for decades in many oceans, and nobody knows why. Fashions in humpback song spread and fade. Sperm whale call *types* are known to last. Nobody here has asked whether the *speed* at which one type is made creeps from year to year. If it does, a comparison of whales across years mixes generations, and a listener needs no exact speed to know a call.

**Two explanations.** Creep: the length of one type changes steadily with the year, alike in several populations or in each its own way. Stable: years differ no more than the order of years would by chance.

## Data

| Series | Source and call | Years |
| --- | --- | --- |
| Caribbean `1+1+3` | [S28V](../../SOURCES.md#s28v-caribbean-repertoires) `FULL`, 5 clicks, gap 1 over gap 3 and gap 2 over gap 4 both above 1.4 | 1981 to 2020 |
| Caribbean even | the same, longest gap under 1.4 times the shortest | 1981 to 2020 |
| Balearic | [S782M](../../SOURCES.md#s782m-mediterranean-dialects), `clean`, 4 clicks | 2003 to 2021 |
| Hellenic | the same | 2005 to 2019 |
| Pacific | [S02](../../SOURCES.md#s02-pacific-codas), 3 to 10 clicks, year centered inside each clan | 1978 to 2017 |

Shape is judged by ratios of gaps, so speed does not decide which calls count. Seen so far: numbers of dates and calls by year. No length was compared with a year.

## Measure

- ln(duration), averaged over a date with at least 3 calls, then over a year. In the Pacific, minus the mean of the clan and click count first, with the slope taken inside clans. **Years count equally.** A series needs 5 years.
- **Slope** in percent per decade, against 20,000 random orders of the years of that series.

## Questions

- **D1, a common creep.** The five slopes, each divided by the spread of its shuffled slopes, have a mean that differs from 0, two-sided p < .05.
- **D2, own ways.** The mean of their squares exceeds that of shuffled years, p < .05.
- Each series is given with its own p, with a limit of .01 for five series.

*Creep:* D1 or D2 passes and at least one series has p < .01. *Not seen:* neither passes. The intervals say how much creep is left open.

**Guard.** Old recordings are on tape. A tape that runs 3% fast makes every call 3% shorter. A creep found only through the years before 1996 will be called a tape effect until shown otherwise, so each Caribbean series is repeated from 2005 on.

## Sensitivity, before the real score

Shuffle years and add a creep of 0, 2, 5 or 10% per decade. Report how often D1 finds it when all series creep, and how often each series does at p < .01.

## Checks

A second program uses medians and the median of slopes between pairs of years.
