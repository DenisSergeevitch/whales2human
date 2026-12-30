# Plan: do sperm whales of the Northeast Pacific follow the warm front of the year, or the calendar?

28 December 2026, @lemonleks. This plan is public before the counts below.

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) heard sperm whales more often in winter off California and more often in summer in the Gulf of Alaska. They explain it by a migration in which the whales track their food, as many hunters of the surface do. In support they show that the months with whales go along with the latitude of the North Pacific Transition Zone, the line at which the surface has 18 °C between 160 and 180° W (their Figure 6). And they write that the whales "appear to respond flexibly to interannual variability in oceanographic conditions".

The front goes north every summer and south every winter. So whatever has a season goes along with it, by the calendar alone. **Our question is what is left without the usual season. In a month in which the front lies further north than is usual for that month, are there more whales than usual in the Gulf of Alaska, and fewer off California?** If they follow the front, it should be so. If they follow the calendar, the front of the year should not matter.

## What we had seen before this plan

- **The Gulf of Alaska, the 73 months of the paper** (read by its authors off the figures of two older studies, 1999 to 2001 and 2007 to 2012). An adviser, GPT-6.3 Astra, had worked it out: r = +0.51 for the months as they are, and −0.38 once the mean of each calendar month is taken from whales and front. For the two older studies alone −0.54 and −0.37. So here we know the answer, against the idea. We tell it again, and it does not count as a test
- **California:** we have not seen this number. From the paper we know that 2016 had the most days with whales
- **The Gulf of Alaska again, with newer recordings** (Posdaljian and others 2024, 2011 to 2019), which the paper did not use here. We have not seen this number either. But we know these whales from [#4585](https://github.com/DenisSergeevitch/whales2human/pull/4585): there are fewer of them while the Pacific Decadal Oscillation is high (r = −0.33), and this index is made of the temperature of the same sea. So this test is not blind
- **The front:** we have made its series and compared it with that of the authors, without looking at whales. See below

## Data

| | Months | Whales |
| --- | ---: | --- |
| California, hydrophone of MBARI off Monterey, August 2015 to December 2022 | 89 | Percent of the days with sperm whales, from the authors' `presence.csv`, as in their Figure 6 |
| Gulf of Alaska, Continental Slope (CB), July 2011 to September 2019 | 67 | Hours with sperm whales over hours recorded, from the hourly table on [Dryad](https://doi.org/10.5061/dryad.4tmpg4fg2) |

**The front** is the mean latitude at which the surface has 18 °C between 180 and 160° W, month by month, 1949 to 2026, from [ERSST v5](https://www.ncei.noaa.gov/products/extended-reconstructed-sst) of NOAA. One series for all years, so that the right years and the wrong ones are treated alike. Without the usual season it agrees with the authors' own series with r = 0.86 (2015 to 2022) and 0.89 (1999 to 2012), and with one made from [HadISST](https://www.metoffice.gov.uk/hadobs/hadisst/) with 0.94 and 0.95.

## The measure

For each month: the whales minus the mean of all months of the same name, and the same for the front. Then r between the two. If the whales follow the front of the year, r is **negative off California and positive in the Gulf.**

**Other years.** Whales and front both change slowly from year to year, so some relation comes by accident. We give the whales the front of other years, moved by whole years as far as the series goes, without one year earlier and later. We count how many of these have an r at least as far in the expected direction.

**Rule,** for each of the two places: at most 5% of the other years, the whales go with the front of the year. 20% or more, there is no sign of it. Between them it is open.

- **The idea holds here** if both places have at most 5%
- **There is no sign of it** if both have 20% or more
- Otherwise the places differ or it is open, and we say which

## Told beside it, not decisive

- The same with the authors' own series of the front, and with HadISST
- The 73 months of the paper
- The Gulf with all its sites, 70 months. The sites come and go, so CB alone is the test
- The front one, two and three months before the whales
- A forecast: each year left out in turn, how well do the calendar alone and the calendar with the front foretell its months?

## What we will not claim

Not that the whales do not migrate: the seasons at both places, one against the other, are not touched. Not that they do not track food: the front is seen at the surface, thousands of kilometres away, and is only one sign of it.

## Amended before the count, 28 December, 20:44 UTC

The adviser read this plan and named five points. No number for California or for CB has been worked out by us at this time.

1. **Who has seen what.** The adviser had worked out the number for California with the authors' own front, and one adjusted for the years, before this plan. It told us so now, and not the numbers. So California with the authors' front is seen by a helper of ours, though not by us. Nobody has seen California or CB with the front from ERSST
2. **The question, said more fairly.** The paper calls its Figure 6 a preliminary comparison of the seasons, and its remark on flexibility rests on 2016 and not on this front. So we ask: **does the latitude of the front in the same month add something about the whales beyond the calendar, in the direction that Figure 6 suggests?** "The idea holds" above now reads "both places support this". "There is no sign of it" reads "the right years do not stand out, and a weaker relation stays possible". CB is another place in the Gulf than that of the paper
3. **Other years, exactly.** Every whole-year move but −1, 0 and +1 for which all months of the whales have a front. The usual season of the front is taken anew from just these months each time. An equal r counts as at least as far. The shares are ranks and no probabilities
4. **A forecast, fixed now.** Each year is left out in turn. From the other years come the mean of each calendar month and one slope on the front without its season. For the months left out: the error of the calendar alone and of calendar and front, as the root of the mean square over all months, and year by year. The same without 2016. California's August to December 2015 is one of its years
5. **What could make a false yes or no, checked in any case.**
   - Both series with a straight trend in time taken out as well as the season. For California also with a step where the hydrophone was replaced, June 2017 left out
   - California after June 2017 alone
   - Only months in which at least 80% of the days (California) or hours (CB) were recorded
   - CB as the percent of days with whales, for days with at least 12 hours recorded, instead of the share of hours
   - **If r changes its sign in one of these, or the support comes from one year or one hydrophone alone, we call the relation unstable, whatever the rank**
6. **How strong must a relation be to be seen?** We plant one: the whales as they are with the front of a wrong year, and to the whales a part of this front is added so that r would be about 0.3, 0.5 and 0.7 in the expected direction. How often does the rule of 5% find it? If it finds 0.5 in fewer than half of the cases, a "do not stand out" says little, and we say so

## Outcome, counted once on 28 December, 20:45:44 UTC

[`count.txt`](count.txt) holds the measure, [`beside.txt`](beside.txt) all that is told beside it. By the rule above:

| | Months | r without the usual season | Other years at least as far | By the rule |
| --- | ---: | ---: | ---: | --- |
| California | 89 | −0.32 | 2 of 67 (3%) | Goes with the front, but **unstable** |
| Gulf of Alaska, Continental Slope | 67 | +0.32 | 4 of 67 (6%) | **Open** |

So neither place supports the idea by the rule, and neither speaks against it. Both lean the way that Figure 6 suggests.

- **California rests on 2016 and on a slow change.** Without 2016 r is −0.19 (16% of the other years), after June 2017 −0.20 (22%), with a trend taken out −0.12 (18%). The sign never changes
- **The slope is steadier.** +0.20 to +0.38 in every check, and 3% to 7% in every rank
- **The 73 older months of the paper go the other way,** −0.35, as we knew before
- **For a forecast the front helps little.** The error falls from 17.6 to 17.1 points off California and from 17.8 to 17.1 on the slope
- **A weak relation could have been missed.** A planted r of 0.3 is found in 46% and 29% of the cases, one of 0.5 in all

After the count one line of `front.py` was mended (the name of an index, without which the part "beside" stopped). No number of `count.txt` depends on it.

*Corrected on 29 December: "+0.20 to +0.38 in every check, and 3% to 7% in every rank" holds for the checks with the front of the same month in `beside.txt`. With the front of the months before it is +0.19 to +0.30 and 3 to 16%, and without one year of whales at a time 3 to 15% ([after.txt](after.txt)). "For a forecast" should read: if the front of the same month is known.*
