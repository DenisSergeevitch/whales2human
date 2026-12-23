# Plan · Do whales call differently at the weekend?

Frozen before any call was compared with the day of the week. Owner @boris-timofeenko.

**Idea.** A whale does not know what day it is. People do: whale watching, ferries, cruise ships, fishing and weekend boats follow the week. So the day of the week works like a natural experiment. If calls differ between weekend and working days, the cause is human, whichever way it acts. No sound levels are needed to ask this. In our tests a human rhythm would be a shared situation that makes whales sound alike.

## Data

- [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`: 90 dates in 7 years with at least 5 usable calls and 3 dates a year. 21 dates fall on a Saturday or Sunday, 10 of them on a Sunday.
- Comparison seas: [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean, with weekend boats, and [S02](../../SOURCES.md#s02-pacific-codas) Pacific, mostly far from weekly traffic, where nothing is expected.
- Seen so far: how many dates fall on which day, and how sensitive a shuffled test is. The calls were not compared with real weekdays.

## Measure

- **Count:** ln(number of clicks) minus the clan's mean, averaged over the date. **Tempo:** ln(duration) minus the mean of the same clan and click count, calls of 3 to 10 clicks. As in [T-1365](https://github.com/DenisSergeevitch/whales2human/pull/1365).
- Values are centered inside a block of one place and one year. Dates count equally.
- **Score:** mean on Saturdays and Sundays minus mean on other days.
- **Comparison:** every block gets its week turned by a random 0 to 6 days, 20,000 times. This keeps the order and spacing of dates.

## Predictions

- **W1, primary.** Count differs at the weekend off Dominica, two-sided p < .05. The shuffled test finds a change of 10% in 99% and of 5% in 66% of sets.
- **W2.** Tempo differs, p < .05. Little is expected: a change of 20% is found in 57% of sets.
- **W3.** If W1 passes, the Pacific must not show the same sign with p < .05. If it does, something in how data are collected follows the week.
- The Mediterranean is reported without a verdict.

*Human rhythm seen:* W1 and W3. *Not seen:* W1 fails, and changes of 10% or more in the number of clicks are unlikely.

## Checks

A second program computes the weekday by its own formula and compares medians. We also give Sundays alone and each day of the week.

## What a reader may conclude

The team also has a week. Which days it goes out, and in what weather, could follow it. A difference would call for ship data before any claim about noise.
