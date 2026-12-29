# How it was done: El Niño and the whales off Hawaii

The evidence behind [the page](README.md), 28 December 2026, @lemonleks, [#4580](https://github.com/DenisSergeevitch/whales2human/pull/4580). The four planned questions with their rules, times and outcomes are in the [plan](plan.md).

## The published models again

[models.R](models.R) goes through the steps of the authors' program. That program still has NPGO at the start, the paper leaves it out, and so did we. All 14 models come out ([control.txt](control.txt)): the variables, the days with detections, and the explained deviance to one decimal place. Differences from the printed tables:

- Blainville's beaked whale at Manawai averages 15 days, printed are 16
- For pilot whales at Manawai our p-values of PDO and SST stand the other way round
- ENSO for rough-toothed dolphins off Hawaii Island has 2.67 effective degrees of freedom, printed are 2.63

**Smaller faults of the files, and what they do.** On 28 February 2010 nothing was recorded. From 24 March to 3 April 2014 the file says recorder 16, and the counts are those of 17. In the later half of ten recorders the hour after midnight stands in the day before. The planned fits keep the names and days of the files. With all of this put right, ENSO stays in the same four of the five models off Hawaii Island and in none of the other two, and PDO in all seven at Manawai ([local.txt](local.txt)).

## Other ways to look

All tried after the planned count of the other years, from [other-years.csv](other-years.csv) ([other-years.txt](other-years.txt)):

| | The right years | Other years that do as well or better |
| --- | --- | ---: |
| ENSO off Hawaii Island, PDO left out | 6 models | 4 of 35 |
| ENSO off Hawaii Island, all five variables, separate blocks | AICc 48 | 7 of 35 |
| PDO at Manawai, ENSO left out | 6 models | 23 of 67 |
| PDO at Manawai, all five variables, separate blocks | AICc 128 | 0 of 67 |
| and with a level of its own for each of the two places of Manawai | AICc 38 | 13 of 67 |

- **PDO left out:** in the right years ENSO and PDO go together (0.58), in the wrong ones less (−0.51 to 0.45). So the right ENSO has to share with PDO
- **Separate blocks:** the paper averages some days of two recorders together. Here each block of days lies within one recorder and has no gap, with the lengths of the paper. Counts are summed, with the number of days as an offset, no variable is screened out, and the model with all five variables is compared with the one without the index

An agent with a program of its own, written from the authors' script, refitted all 102 series of other years and found the same numbers.

## The boats

[boats.py](boats.py), [boats.txt](boats.txt), not planned. The table of Barrios and others has 45 field periods, 2002 to 2022. El Niño is an index of 0.5 or more, La Niña −0.5 or less, as in their paper. The recorder is the [mended hourly table](https://github.com/DenisSergeevitch/whales2human/pull/4540), 2008 to 2019, with more deployments than the climate study: 24 for Blainville's beaked whale and 23 for the goose-beaked whale, because the release has no labels of it for deployment 3. The ranges leave out one field period or one deployment at a time.

- **The five sightings,** [placed by the day of the search](#the-five-sightings-and-the-search): by the authors' index the period of November 2004 is neutral (0.4), so the ratios do not change. NOAA's index of today makes it an El Niño (0.56), and the ratios go from 2.15 to 2.42 and from 1.58 to 1.90
- **The paper itself shows the gap:** its text has 27 goose-beaked and 15 Blainville's beaked whales sighted in El Niño, the table of rates has 24 and 13. The difference is these five. Their month in the list, December 2004, has an index of 0.5, just El Niño by their limit
- **Their test over the three phases** (Kruskal and Wallis on the rates of the periods): p = 0.094 for goose-beaked whales from the open table, 0.090 in the paper, and 0.072 with the five back. For Blainville's 0.042 and 0.028. With NOAA's index of today and the five back 0.023 and 0.069
- **One sighting without a visual cue:** the paper takes only sightings cued by a splash, a blow or a fin. In the list a Blainville's beaked whale of September 2002, in El Niño, has "Not recorded". Without it, and with the five back, p is 0.099 and not 0.028, and El Niño over La Niña 1.97 (1.1 to 3.6). A missing note does not mean that it does not belong there
- **Other years:** with NOAA's index and the five back this test is as strong in 1 of 25 other years for goose-beaked whales and in none for Blainville's. Without the five in 4 and 3
- One more sighting, of a goose-beaked whale in November 2022, has no period of its month in the released table

## The five sightings and the search

Do the five belong to the 91 hours? The authors' repository has the track of the search itself, a point every five minutes, 48,047 in all ([15 MB](https://github.com/dannybarrios/enso_beaked/raw/c2a87d44a894bb02ba412af886f1fb594ce81096/CSVs/Effort_Oct2022_GIS_Enso_comb_beaked_oneffort_375m_HI_Island.csv)). [boats.py](boats.py) sets both files against it ([output](boats.txt), lines 1 to 12):

- **The hours are these points.** For all 45 periods the number of points with the same year and month is the number behind the hours of the table. A period can run over the end of a month, because the authors joined short ones
- **The period of November 2004** is lines 4326 to 5417 of the track: 1,092 points, 91 hours, 18 November to 9 December 2004, all with the month 11. [The table](https://github.com/dannybarrios/enso_beaked/blob/c2a87d44a894bb02ba412af886f1fb594ce81096/CSVs/hawaii_sighting_rates_by_consecutive_times_justsearching.csv#L6) counts 0 and 0 sightings in it
- **All 149 sightings against the track:** 143 lie on a day within the period of their own year and month. These five do not, because the list gives them the month 12, and the track has no month 12 in 2004. The sixth is of 13 November 2022, after the last point of the track, 28 October

| [Line of the list](https://github.com/dannybarrios/enso_beaked/blob/c2a87d44a894bb02ba412af886f1fb594ce81096/CSVs/Allsightings_biasremoved_perbelow30hradj_oneffort_375m_HI_Island.csv#L19-L23) | Met | Whale | Points of search on that day, lines of the track | The nearest point |
| --- | --- | --- | --- | ---: |
| 19 | 21 November 2004, 11:39 | Goose-beaked | 67, 4528 to 4594 | 4 min |
| 20 | 23 November, 07:55 | Blainville's | 41, 4620 to 4660 | 3 min |
| 21 | 28 November, 10:02 | Goose-beaked | 107, 4795 to 4901 | 2 min |
| 22 | 28 November, 12:22 | Goose-beaked | the same | 2 min |
| 23 | 9 December, 08:06 | Blainville's | 69, 5349 to 5417 | 3 min |

So the five fall into the search of this period and are missing from its count. Whether the authors had another reason to leave them out, only they can say. The text of the paper counts them.

## Run it

```sh
# HOURS: hawaii-hours.csv.gz of T-4540. DAILY: the folder with the release, meiv2.data and pdo.txt. inputs.sha256 has what we used
python3 days.py HOURS DAILY && python3 mend.py HOURS DAILY
for how in control without recorders mended; do Rscript run.R $how DAILY > $how.txt; done
Rscript run.R draws DAILY 1 200 > draws.txt
Rscript run.R local DAILY HOURS > local.txt
(echo how,site,index,years_moved,models_that_keep_it,aicc_saved,by_class
 for how in planned alone worth; do Rscript run.R years DAILY Hawaii -30 7 $how; Rscript run.R years DAILY Manawai -60 9 $how; done
 Rscript run.R years DAILY Manawai -60 9 places) > other-years.csv
python3 tell.py > other-years.txt
python3 boats.py HOURS DAILY > boats.txt
```

R 4.6 with mgcv 1.9-4 and MuMIn 1.48, Python 3.12 with NumPy, pandas and SciPy. All of it takes one to two hours on one core. The hourly table is [this version](https://github.com/lemonleks/whales2human/blob/9f72153798d25167be30b22984288a2e63c26394/experiments/false-silence/hawaii-hours.csv.gz), NOAA's files are [meiv2.data](https://psl.noaa.gov/enso/mei/data/meiv2.data) and [pdo.txt](https://www.ncei.noaa.gov/pub/data/cmb/ersst/v5/index/ersst.v5.pdo.dat) of 28 December 2026.
