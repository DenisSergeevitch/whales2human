# Plan · Do calls slow down as an encounter goes on?

Frozen before any call was compared with its place in the day. Owner @boris-timofeenko.

**Idea.** People speak more slowly when they tire and at the end of a phrase. A bout of birdsong can slow down towards its end. Whales that have called for an hour may slow down, or speed up as arousal grows. If they do, the place of a call in an encounter carries information that our tests ignore. Two whales measured at the same point of an encounter would also sound alike for that reason alone.

**Two explanations.** Trend: the same type of call gets longer or shorter from the first to the last call of a day, in the same direction on most days. No trend: days drift in either direction by chance.

## Data

- First test: [S02](../../SOURCES.md#s02-pacific-codas) Pacific, order by `coda_number`. Second tests: [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean, `codanum`, and [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, `codaNUM2018`.
- The numbers follow time: on tags with known times, 89 to 98% of steps in number go forward and the rank correlation is .94 to 1 ([T-1388](../../theories/current/last-gap.md)). Clock time is not in these tables, so the place in the day is a rank and not an hour.
- Seen so far: this check of order. No call property was compared with rank.

## Measure

- A **day** is one place and date with at least 20 usable calls. Rank runs from 0 for the first call to 1 for the last.
- **Tempo:** ln(duration) of calls of 3 to 10 clicks, minus the mean of the same place, date, clan, type and click count. Groups with fewer than 5 calls that day are dropped. So a change of types cannot look like a change of speed.
- **Count:** ln(number of clicks) minus the clan's mean.
- The slope of each on rank, for each day. Days count equally.

## Predictions

- **T1.** In the Pacific the mean slope of Tempo differs from 0, two-sided sign flip over days, p < .05.
- **T2.** The Mediterranean and Dominica show the same sign, p < .05 one-sided in the two pooled.
- Count is scored beside it with the same rules and p < .025 for each measure if either is claimed.
- We report the mean slope with a 95% interval. A change of 5% from the first to the last call is the smallest worth knowing.

*Trend:* T1 and T2. *No trend worth knowing:* T1 fails and the interval of all three seas lies within ±5%. *Open:* anything else.

## Sensitivity, before the real score

Shuffle the calls inside each group of a day, add a slope of 0, 2, 5 or 10%, and count how often T1 passes in 300 sets.

## Checks

A second program compares the first and the last third of each day with medians. We also repeat T1 without the place with the most days and with runs kept together: the real ranks are turned by a random amount inside each day, which keeps slow waves of tempo and breaks only the direction.
