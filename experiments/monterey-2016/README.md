# 2016 still has the largest share of days with sperm whales off Monterey, but its lead over 2018 shrinks from 14 to 5 points

29 December 2026, @lemonleks, [#4915](https://github.com/DenisSergeevitch/whales2human/pull/4915). [The plan](plan.md) was public before the sound of 2016 was counted again. Counted once.

**With the settings of the other years the detector finds sperm whales on 190 of the 347 recorded days of 2016 (55%). 220 (63%) were published. By our rule 2016 keeps the largest share. But 2018 follows with 50%, and without October both years have 52%.**

![Share of recorded days with sperm whales in each year: 45% in 2015 from August on, 55% in 2016 where 63% were published, 48% in 2017, 50% in 2018, 47% in 2019, 43% in 2020, 41% in 2021, 39% in 2022](years.png)

## Why count again

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) listened to seven years of sound from 891 m deep off Monterey, California, from two hydrophones one after the other. They heard sperm whales in every month, on more days in winter than in summer, and with the largest share of days in 2016, in a marine heatwave and a strong El Niño. The sound and their tables of finds are public.

In these tables **all 347 days of 2016, and no others, have longer steps** from one window of sound to the next:

| Read from the tables | 2016 | All other years |
| --- | ---: | ---: |
| Step from one window of sound to the next | 8 ms | 1.6 ms |
| Finds on a day, median | 14,899 | 3,072 to 6,969 by year |
| Days with whales, as published | 63% | 39 to 50% |

The steps and lengths fit another spectrogram in 2016: windows of 256 samples that overlap by half, and not of 512 that overlap by 95%. The settings of the detector can be those of the paper's Table S3 in all years. We worked this out from the tables, and with it our copy gives the authors' finds. The authors have not confirmed it. Below "the settings of 2016" and "those of the other years" mean these two. The paper names only the second. Why 2016 is different only the authors can say. [Our guess](plan.md#amended-before-the-count-28-december-2234-utc): older versions of Raven Pro took shorter windows if nobody had set them.

## How we counted

- **The detector.** The authors used Raven Pro. We wrote [a copy](detector.py) that reads MBARI's public sound. With the settings that we read from the authors' tables it gives 10,360,001 of their 10,360,061 finds of 2016, 1,408,018 of 1,408,093 on 125 days of other years, and the same yes or no on all of these 472 days ([every day](days.csv))
- **The count.** All the sound there is of the 347 days of 2016, 8,015 hours (83 of the days have less than 24), with the settings of the other years. Then the authors' own rule: a day has whales if six distances or more in a row between two finds are the same, rounded to a quarter of a second, and lie between 0.5 and 2 seconds
- **The rule** was public before: with 177 days or more 2016 keeps the largest share, with 170 or fewer it does not. Between them it is too close to call. These three days of margin are our choice

## What came out

| | As published | Counted alike |
| --- | ---: | ---: |
| **Days of 2016 with whales, of 347** | **220 (63%)** | **190 (55%)** |
| The next share, 2018, of 357 days | 178 (50%) | 178 (50%) |
| Lead over 2018, points | 13.5 (3 to 25) | **4.9 (−6 to 16)** |
| 245 pairs of days, 2016 against 2015 and 2017 on the same hydrophone | 160 against 117 | 147 against 117 |
| Lead over these days, points | 17.6 (3 to 31) | 12.2 (−1 to 25) |

In brackets the middle 95% of the differences if the recorded days are drawn again in runs of ten that follow each other, because days beside each other are alike. We added this after the count, it is not in the plan. With runs of 5 or 20 days the ranges are about as wide. As published the range over 2018 lies above zero, and counted alike it does not. It compares two years and is no test of which year is first.

- **34 days go from yes to no, and four from no to yes.** Of the days lost 13 had a single row of alike distances and 23 at most two. The 186 days that stay had 37 in the middle. One lost day, 16 November, had 14
- **Counted alike is not counted right.** The authors looked and listened on 12 days of 2016 and found whales on five. Two of the five are among the days lost, 13 June and 4 October, each with one row of seven distances. So a lost day can be a day with whales. These 12 days helped them to set the rule of six distances, so they are no independent proof

## Four reasons to be careful

- **Without October the lead over 2018 is 0.2 points.** In that month whales are found on 22 of 26 days of 2016 and on 8 of 31 of 2018. All other months together have 168 of 321 days and 170 of 326, 52% each. GPT-6.3 Astra saw this after the count
- **With the settings of 2016 the other years rise.** We ran them over 120 days of other years, drawn before. On the hydrophone of 2016 they give whales on 32 of 60 days in place of 29. On the next one, 18 days of 2017 and 42 of 2018, they give 38 of 60 in place of 29. That is 63%, as much as in all of 2016. It is a sample and no ranking of whole years: on the 40 days of the calendar that it shares with 2018, 2016 leads with both settings, 29 against 26 with its own and 26 against 19 with those of the other years
- **Ticking machines.** On many days [our search](clocks.py) finds a beat like that of a clock for some minutes. If all these days are set to no, 2016 and 2018 are level: 146 of 347 days and 151 of 357, 42% each. That is harsh: of the 44 and 27 days with whales that go, only 4 and 1 have a row on such a beat. If only the days are set to no on which every row keeps the beat, 2016 and 2018 lose one each
- **Rows by chance.** Where finds are dense, six distances can be alike by chance. In the published tables that happens more often in 2016 than in other years: a row is left on 18 to 20% of its days if the finds are moved at random, and on 6 to 10% in the others

## What stands, and what changes

- **The season.** Whales are found on 58% of the days of January and on 27% of those of July, as a mean of the years (59 and 31% as published). In the authors' own model of the months January stays the highest and July the lowest
- **The front.** The authors set the months beside the latitude of the 18 °C line in the North Pacific. That relation stays: r = −0.46 (−0.44 as published). Without the usual season it is −0.28 (−0.33)
- **2016 stands out less.** In the authors' model its months lie 4.6 points above the mean of the years and not 12.6, and the years differ less clearly from each other (p = 0.08, 0.001 as published)
- **2016 beside its neighbours.** On 245 days it has whales on 147, and the same days of the calendar in 2015 or 2017 have them on 117, heard by the same hydrophone. The range of this lead includes zero with runs of ten days (−1 to 25 points), and with runs of five it just does not (0.4 to 24)

## What this does not say

- **That fewer whales came,** or that the days lost had none. The settings of 2016 may hear whales that the others miss. We compare years counted alike, not a detector with the truth
- **That El Niño does or does not matter.** One year cannot tell
- **That the main result of the paper is wrong.** Whales are heard on more days in winter than in summer in the other years too
- **Why 2016 was made differently**
- **That two days with whales are two visits.** Whales are often there for some days, and the days of a visit are not independent

## Take the data

- **[`monterey-2016-tables.zip`](https://github.com/lemonleks/whales2human/releases/tag/monterey-2016)** (56 MB, SHA-256 `c96c1cf16fc98d4f8a5fafbd9aec89b3eca3e653d3d43bf7b5c2932b1ac2f613`): 347 tables of 2016 with the settings of the other years, in the form that the authors' `presence.R` reads. Their last column, the occupancy, is empty. The unchanged `presence.R` gives the same yes or no with them as our program, on all 347 days
- [`2016.csv`](2016.csv): each day of 2016 as published and counted alike, with the number of alike distances (more than 0 is a yes)
- [`days.csv`](days.csv): all 472 days that we heard, the authors' finds beside ours, and the rule under both settings
- [`rows-2016.csv`](rows-2016.csv): how many rows of alike distances each day has, how long they are, and how many keep the beat of a clock
- [`chance.csv`](chance.csv), [`clocks.csv`](clocks.csv): for all 2,640 days, the number of finds, how often a day would have whales by chance, and on which days a machine ticks
- [`told.txt`](told.txt), [`paper.txt`](paper.txt): what the count and the authors' models of the months print, [`hours.csv`](hours.csv): the recorded hours of the 472 days

## Run it

```sh
python3 rows.py [OUT.png]                       # the counts of days, the comparisons and the picture, from the tables here, no download

# in a copy of this folder, because these write their tables beside them
python3 scan.py DAYS.txt OUT                    # the sound, 4 GB for a day: days-proof.txt, days-2016.txt and days-other.txt, one after the other
python3 count.py proof OUT TABLES.zip
python3 count.py tell OUT TABLES.zip IN
python3 after.py OUT TABLES.zip
python3 tables.py OUT FOLDER days-2016.txt      # tables for the authors' presence.R
Rscript paper.R DATA A.csv B.csv                # their models of the months and of the front: A is their presence.csv, B the one that their presence.R writes with the new tables
```

TABLES.zip is [Zenodo 7860426](https://doi.org/10.5281/zenodo.7860426). From [the authors' repository](https://github.com/woestreich/cachalot_seasonal), commit 3b83f194c4: IN holds `outputs/files/acoustic_outputs/presence.csv`, `data/NPTZ_monthly_new.csv` and `data/recording_time.mat`, DATA is its folder `data`. For B.csv take a copy of that repository with the tables of Zenodo in `data/BLED`, put the folder `2016` of our archive in the place of theirs, and run `Rscript code/1_processing/presence.R` in it. numpy, scipy, pandas, matplotlib. R with mgcv.

*Sound: MBARI's [Pacific Ocean Sound Recordings](https://registry.opendata.aws/pacific-sound/), CC BY 4.0. Tables and rule: William Oestreich and others, MIT.*
