# Does the warm front of the month tell more about where sperm whales are heard than the calendar does? Undecided

29 December 2026, @lemonleks, [#4930](https://github.com/DenisSergeevitch/whales2human/pull/4930). [The plan](plan.md) was public before the counts. Counted once, on 28 December.

**A published study made a preliminary comparison: months in which sperm whales are heard often go along with the latitude of a warm front that wanders north every summer. So does everything that has a season. We took the usual season out of both. Off California a relation is left and passes our first line, but without the single year 2016 it is weak. On the slope of the Gulf of Alaska it stays just short of the line. So neither place decides.**

**[Later California months, 2023–26](monterey.md).** The new years do not stand out (54 of 73 shifts as far in the expected direction). The short series seldom detects a relation of the earlier size.

## The question

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) heard sperm whales more often in winter off California and more often in summer in the Gulf of Alaska, and explain it by whales that track their food. In their Figure 6, which they call preliminary, the months go along with the latitude at which the sea surface has 18 °C.

If the whales follow the front and not only the calendar, then in a month in which the front lies further north than is usual for that month, whales should be heard in more hours than usual in the Gulf, and on fewer days off California.

## What came out

r is the relation without the usual season. To see what accident can do we gave the whales the front of other years, and counted how many of these have an r at least as far in the expected direction. Our line was 5%. These are ranks among years that overlap, and no probabilities.

| | Months | r | Other years at least as far | By the rule |
| --- | ---: | ---: | ---: | --- |
| California, 2015 to 2022 | 89 | −0.32 | 2 of 67 (3%) | Goes with the front, but unstable |
| The same with [2016 counted like the other years](https://github.com/DenisSergeevitch/whales2human/pull/4915) | 89 | −0.30 | 0 of 67 | The same |
| Gulf of Alaska, Continental Slope, 2011 to 2019 | 67 | +0.32 | 4 of 67 (6%) | Open |

- **California rests on 2016 and on a slow change.** Without 2016 r is −0.19 (16% of the other years are as far), after the hydrophone was replaced in June 2017 −0.20 (22%), with a trend in time taken out −0.12 (18%). By the plan we call that unstable
- **The slope in the Gulf is steadier:** +0.20 to +0.38 in all checks with the front of the same month, and 6 to 7% of the other years as far. With the front one to three months before it is +0.19 to +0.30, and 3 to 16%
- **Within a year hardly anything is left.** If the mean of each year is taken out as well, r is −0.04 off California (27 of 67 other years as far) and +0.11 on the slope (21 of 67). So what we see is mostly a difference between whole years. We tried this after the count, on the advice of GPT-6.3 Astra
- **On the slope a small choice decides.** We had divided the hours with whales by the time recorded, and our checks of coverage had counted rows of the table. After the count we tried both by time, both by rows, days in place of hours, and each hour once. r stays at +0.19 to +0.33, and 3 to 5 of the 67 other years are as far. With 3 the slope would have met our line, with 4 it does not. If one year of whales at a time is left out, 3 to 15% are as far ([after.txt](after.txt)). Other choices help the idea: GPT-6.3 Astra worked it out with a program of its own, and with the line of 17 °C both places have 3 of 67, with the years from 1982 on 1 of 34. California still loses its support without 2016
- **The 73 older months of the paper go the other way,** −0.35. They come from another place in the Gulf, Ocean Station PAPA in the open sea. We knew that before the plan, as −0.38 with the authors' own series of the front
- **Knowing the front helps little.** If each year is left out in turn and its months are worked out from the other years and the front of the same month, the error falls from 17.6 to 17.1 points off California and from 17.8 to 17.1 on the slope. That is no forecast, because the front of that month has to be known
- **A weak relation could have been missed.** We planted relations into these whales with the front of each wrong year in turn. An r of exactly 0.3 passes the rule in 30 of 67 cases off California and in 19 of 67 on the slope, one of 0.5 in all. (Until 29 December this check had taken in the right year and those beside it, 32 and 20 of 70)

## What this does not say

- **That the whales do not migrate.** Winter off California and summer in the Gulf are not touched by this
- **That they do not track food.** The front is seen at the surface, thousands of kilometres away, and is only one sign of it
- **That the paper is wrong.** It called its figure a preliminary comparison of seasons

## Run it

```sh
python3 front.py count IN       # count.txt
python3 front.py beside IN      # beside.txt, all checks
python3 front.py after IN       # after.txt, other ways to count the hours, added after the count
```

[`front.csv`](front.csv) is the latitude of the front, month by month from 1949 on, from NOAA's ERSST v5 to November 2026 and from HadISST to June 2026, both read through NOAA's ERDDAP. The first five files of [`inputs.sha256`](inputs.sha256) go into IN, it says where they are. Dryad may ask for a login. The last two are the tables of the sea surface from which `front.py line` has made `front.csv`. [`alike.txt`](alike.txt) is California with 2016 counted like the other years: `python3 front.py alike IN 2016.csv`, with the table of [#4915](https://github.com/DenisSergeevitch/whales2human/pull/4915). Nothing is written, everything is printed. numpy and pandas 2.

*Whales: Oestreich and others (MIT) and Posdaljian and others 2024 ([Dryad](https://doi.org/10.5061/dryad.4tmpg4fg2)). Sea surface: NOAA ERSST v5 ([Huang and others 2017](https://doi.org/10.1175/JCLI-D-16-0836.1)). HadISST1 data were obtained from https://www.metoffice.gov.uk/hadobs/hadisst/ and are © British Crown Copyright, Met Office, 2003, provided under an [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/2/) ([Rayner and others 2003](https://doi.org/10.1029/2002JD002670), www.metoffice.gov.uk/hadobs).*
