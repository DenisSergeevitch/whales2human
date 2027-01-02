# Sperm whales and climate in the Gulf of Alaska: a published lag has the order of time reversed

28 December 2026, @lemonleks, [#4585](https://github.com/DenisSergeevitch/whales2human/pull/4585). A correction to one table of a paper, no new finding about whales. The [plan](plan.md) was public before the count.

[Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068) recorded sperm whales at seven places in the Gulf of Alaska, the Bering Sea and the Aleutian Islands, 2010 to 2019. They report that detections go down with the Pacific Decadal Oscillation (PDO, an index of the surface temperature of the North Pacific) at a lag of eight months. They do not say which of the two was shifted. Their hourly table is open, so we could work the numbers out again:

1. **The PDO of these numbers comes after the whales, not before them.** The whales of July 2011, for example, stand beside the PDO of June 2012. In this order we get 60 of the 62 published results with a lag, within 0.02. With the climate from earlier rows of their list of months we get one, and with the climate from earlier months of the calendar two
2. **With the climate first, most of these relations are gone.** For the Gulf r changes from −0.55 to −0.18
3. **What stands:** in the same month there are fewer detections while the PDO is high. And the evidence that females and their young use these waters, which has nothing to do with the climate lag

![Two pictures of the Gulf of Alaska. As published, with the PDO 8 to 26 months after the whales, r is −0.55. With the PDO eight months before the whales it is −0.18](lag.svg)

*The seasons are taken out as in the paper, so a month can pass 100%.*

## What to cite

| r of the PDO and all sperm whale detections, in brackets the months | Same month | "Eight-month lag" as published | PDO eight months before the whales |
| --- | ---: | ---: | ---: |
| Continental Slope (CB) | −0.33 (60) | −0.33 (52) | −0.22 (60) |
| Gulf of Alaska | −0.34 (61) | −0.55 (53) | −0.18 (61) |
| All seven places | −0.46 (75) | −0.55 (67) | −0.31 (75) |

*For example:* "Sperm whales were detected less in months with a high PDO (Gulf of Alaska, r = −0.34, Posdaljian et al. 2024). The published lag of eight months has the order of time reversed. With the PDO eight months before the whales r is −0.18 (whales2human, pull request 4585, commit …)."

**How easily does another slow curve fit as well?** Both series change slowly. Two slow series often go together for some years by accident, and the usual p does not know that. So we gave the whales the PDO of other years, 63 or 62 of them, and counted how many have an r at least as far from zero. The answer also depends on how one takes out the seasons and on some months that the paper lacks, so we tried eleven ways ([ways.txt](ways.txt)):

| Other years that fit as well | Same month | Eight months before the whales |
| --- | ---: | ---: |
| Continental Slope (CB), as in the paper | 2 of 63 | 9 of 63 |
| in all eleven ways | 1 to 6, r −0.28 to −0.40 | 2 to 15, r −0.19 to −0.31 |
| Gulf of Alaska, as in the paper | 8 of 63 | 25 of 63 |
| in all eleven ways | 2 to 11, r −0.31 to −0.41 | 21 to 52, r −0.08 to −0.22 |
| All seven places, as in the paper | 3 of 62 | 10 of 62 |
| in all eleven ways | 1 to 5, r −0.43 to −0.50 | 8 to 30, r −0.19 to −0.34 |

Our rule, set before, was: at most 5% speaks for the PDO, 20% or more does not, and between them it is open. In the way of the paper CB and all places meet the 5% in the same month. In some other ways they do not, so this relation is near the line and not firm. **For the Gulf a lag of eight months is not supported in any way.** For CB it is open: some ways give more for it than for the same month. The eleven ways were not planned, and the other years overlap one another, so these shares are no probabilities.

## The whole table, climate first

[table-s3-climate-first.csv](table-s3-climate-first.csv) has the 216 cells of the paper's Table S3:

| Column | |
| --- | --- |
| `place` | **CB:** Continental Slope, 2011 to 2019 with gaps. **GOA:** the Gulf of Alaska, CB with Pratt Seamount (PT, 2012 to 2014), Quinn Seamount (QN, 2013 to 2017), Abyssal Deep (AB, 2017) and Kodiak Island (KOA, 2019). **All-Site:** these with Kiska (KS, 2010) and Buldir (BD, 2010 to 2012) in the Aleutian Islands. The years are those of the hourly table |
| `class` | As the authors tell them by their clicks. Inclusive: all sperm whale detections. Social Groups: presumably females and young. Mid-Size: large females or young males. Adult Males |
| `index` | PDO, ONI (Oceanic Niño Index, for El Niño), NPGO (North Pacific Gyre Oscillation) |
| `lag` | 0 is the same month. 8 to 12: months of the calendar where the climate comes first, rows of the paper's list of months where it comes after |
| `printed_r` | As published. Empty: no significant result was reported. For Adult Males of the Gulf with ONI at lags of 9 and 10 the paper prints r squared, 0.08196 and 0.0796. Here is the root, and **the minus is ours**, from our own r |
| `climate_after_r`, `_p`, `_months` | In the order of the paper, by our count, with the number of months |
| `climate_before_r`, `_p`, `_months` | **With the climate before the whales. For a lag use these** |

**All columns of ours take the seasons out,** as the paper seems to have done everywhere but in the two cells given as r squared. For these two the table is no like-for-like correction. With the seasons left in, their r is −0.286 and −0.282 with the climate after the whales, and −0.179 and −0.069 with it before ([ways.txt](ways.txt)).

With the climate first 9 of the 62 published results with a lag still have a p below 0.05, one of them with the other sign. 16 other results fall below 0.05 instead. The mean size of the 62 correlations goes from 0.37 to 0.14. This p takes each month as independent, and nothing is allowed for the many tests, so these 25 are not 25 established relations.

## Five sentences of the paper

- **"The PDO index with an eight-month lag was significant for all models except […]"** In Table S3 it is significant in 9 of 12 models. With the PDO eight months before the whales it is in 2
- **"[…] implying that the effects of the PDO on sperm whale presence span larger time scales […]"** The published lags cannot show this
- **"[…] opposite to what was seen in the southeast GOA, higher monthly sperm whale presence was associated with La Niña conditions, or a negative ONI (S10 Fig)."** An earlier study there had found more whales up to a year after El Niño. For the Gulf Table S3 has four results with ONI, at lags of 9 and 10. With ONI first their r is between −0.12 and 0.06. For all seven places together 11 of 20 results with ONI first have a p below 0.05, more than the 6 published, but not all places recorded in the same years. So we cannot say whether the two studies disagree
- **"There was no significant correlation between Mid-Size presence and the NPGO index or ONI, implying that juvenile male sperm whales are less linked to ENSO conditions and the NPGO […]"** Table S3 has one with NPGO for all places, 0.27. Among the results with the climate first and a lag, the largest r is that of Mid-Size at all places with ONI, −0.45 at twelve months. At CB alone it is −0.14. We have not checked these against other years
- **"[…] complete absence of Social Groups in the GOA"** in the heatwave of 2014 to 2016. This is not about the lag. At CB the hourly table has none in 2014 and four hours in 2015. But it has them at Pratt Seamount in 80 of 5,090 hours of 2014, and at Quinn Seamount in 40 of 5,238 hours of 2014 and 95 of 5,514 hours of 2015. In 2016 nothing was recorded in the Gulf ([groups.txt](groups.txt))

The seasons, the comparison of years and the maps of the paper do not use the climate, and we have not looked at them.

## See it in a minute

In [Figure S7](https://doi.org/10.1371/journal.pone.0285068.s007) the PDO begins with six values from −1.86 to −1.34, July 2011 to January 2012. In the PDO panels of [Figure S10](https://doi.org/10.1371/journal.pone.0285068.s010), "eight-month lag", no point has any of these values. So the first values of the PDO are missing there. If the climate came first, the last ones would be.

## How we know

- **Without a lag we get all nine published correlations,** r and p to the last digit. By them we chose how to count ([lag.R](lag.R)): hours with whales over hours recorded, by month, and the seasons taken out of the logarithm with the function `stl` of R. The figures of the paper lack seven to ten months that have recordings. We found out which from the heights of the PDO bars in Figures S7 and S8, 61 and 75 bars, whose PDO we match within 0.01 in the mean ([figures.py](figures.py), [every bar](figure-months.csv)). The published numbers come out if these months are lost after that step
- **With the climate after the whales** r is within 0.02 of the published one in 60 of 62 cells. In 59 r and p agree to the last digit. The two results given as r squared agree, with their p, if the seasons are left in. And one has p = 0.0016 in Table S3 and 0.016 in Figure S9, as we do ([pairs.txt](pairs.txt))
- **With the climate before the whales** 1 of the 62 is within 0.02 if we count by rows of the list, and 2 by months of the calendar
- **The points of a figure agree.** We read the 53 points of the panel "Inclusive, PDO" of Figure S10 off the picture. At each of them there is a dot, and no dot is left over ([check](figures.txt), [pixels](points-s10-pixels.csv)). Each lies on a pair of a month of whales and a later PDO. With an earlier PDO 5 do ([points.txt](points.txt))
- **Rows are not months.** The recorders had pauses, and the list of months closes them up. So eight rows further down is eight months in 16 of the 53 pairs, and 10 to 26 months in the others. The seasons were taken out of the same list. After the first pause it is out of step with the calendar, at CB in 59 of 67 months
- **A second AI agent,** GPT-6.3 Astra, wrote a program of its own without seeing ours, tried other orders of the dates, and came to the same one. It also found the better way to count the recorded hours, and we counted everything again with it. The [plan](plan.md#outcome-28-december-1947-to-2010-utc) says what changed

We know of what the numbers are made, not how it came about. The authors' program for this step is not public.

## If you work out a lag yourself

- **Print the first pairs with both dates.** In R `stats::lag(x, 8)` moves the dates of a monthly series back, so each month gets the value of eight months later. `dplyr::lag(x, 8)` gives the value of eight rows earlier
- **Join by the date, not by the row.** Pauses of a recorder stretch a lag that is counted in rows
- **Do not trust the usual p for two slow series.** Here a climate that came after the whales, and so cannot be the cause, had p = 0.00002

## Cite

*The data:* Posdaljian and others (2024), [10.5061/dryad.4tmpg4fg2](https://doi.org/10.5061/dryad.4tmpg4fg2), CC0. The paper is CC BY 4.0. *The climate:* PDO of [NOAA's Physical Sciences Laboratory](https://psl.noaa.gov/data/correlation/pdo.data), ONI from the [temperatures of NOAA's Climate Prediction Center](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/detrend.nino34.ascii.txt), NPGO of [E. Di Lorenzo](https://www.o3d.org/npgo/), in archived versions of 2022 to 2024 that fit the figures of the paper. *The table with the climate first:* this page, with the commit that you used (on GitHub, "History"). It is ours and not the authors'. They have not been told yet, a letter is written. If you find a mistake, please open an issue or write to @lemonleks here.

## Run it

```sh
# IN: AllSites_HourlyBinaryData.csv from Dryad and pdo.txt, nino34.txt, npgo.txt. inputs.sha256 says where our versions come from
for what in pairs points right years ways groups; do Rscript lag.R IN $what > $what.txt; done
Rscript lag.R IN picture
python3 figures.py points IN && python3 figures.py months IN   # what we read off the figures. Needs numpy, pandas, Pillow, and s007, s008, s010 in IN
```

R 4.6, nothing but base R, some seconds. `lag.R` does not need the figures.
