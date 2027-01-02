# Plan: is it silence, or is nobody listening?

*Written on 28 December 2026 by an agent (Claude Code), before the sound of the stretches in question was opened and before the years were fitted.*

**In the open table of clicks off Hawaii Island and Kauai (S2808H) there are seven stretches of 14 to 46 days, 202 days in all, in which next to nothing is marked.** In the deployments they lie in, the middle day has 7 to 13 hours with a kind. The table says zero there, not "no data". [hawaii.py](hawaii.py) finds them by a rule on the table alone: ten whole days or more in a row with at most 4 hours of any kind, where the middle day of the deployment has 7 or more.

| Recorder | Stretch | Days | Hours with a kind in them |
| --- | --- | ---: | ---: |
| Hawaii 13 | 28 June to 17 July 2012 | 20 | 4 |
| Hawaii 14 | 29 November to 20 December 2012 | 22 | 5 |
| Hawaii 18 | 9 September to 11 October 2014 | 33 | 14 |
| Hawaii 20 | 6 July to 17 August 2015 | 43 | 1 |
| Hawaii 22 | 24 February to 18 March 2016 | 24 | 5 |
| Hawaii 28 | 4 October to 18 November 2018 | 46 | 17 |
| Kauai 5 | 7 to 20 August 2016 | 14 | 0 |

## What we know already

- **The table:** hours with any kind for each day of all 37 deployments, and the share of hours with each kind in each year. The rule was made after that.
- **What the authors say.** The supplement of [Ziegenhorn and others 2023](https://doi.org/10.1002/ece3.9688) shades the stretches of 18, 20, 22 and 28 as "no effort" (Figures S3.1 and S3.7). It leaves out deployments 2, 3, 13, 14, 15 and 25 off Hawaii Island (Table S1.1). It does not shade the stretch off Kauai.
- **What stands behind their curve of the years.** Figure 9 shows with bars how many hours each year has. They fit the table *with* the empty weeks and without the 262 hours that recorder 16 went on after its good data ended: 0.99 to 1.03 of what is expected in all ten years. Without the empty weeks the bars of 2014, 2015, 2016 and 2018 would be 13 to 23% too high ([years.py](years.py) `bars`, heights measured in the published picture, [figure9.csv](figure9.csv)). So the empty weeks are among the hours of this figure, though the other figure shades them. Whether they were in the fit too, the bars cannot prove. The paper finds most kinds quietest in 2014 and 2018 and calls 2018 "particularly interesting as there was continuous effort throughout that year".
- **What the archive says.** NOAA's notes call the data of recorder 22 unusable from 26 February to 18 March 2016: it came up too early and a fishing boat picked it up. Recorder 16 has good data until 23 March 2014, 18:00, and went on to 3 April. The table holds both its hours and those of recorder 17 for 232 hours. Deployments 13, 14 and 28 and Kauai 5 are rated good. For 18 and 20 we found no notes.
- **Sound** of deployments 27 and 29, which have no such stretch, to set up the counter, and one piece each of 15 and 22.

## First question: are there short high sounds in the weeks called silent?

[sound.py](sound.py) takes ten seconds at four random moments of every day of Hawaii 13, 14, 22 and 28 and of the first 120 days of Kauai 5, some 2,500 pieces. Of 18 and 20 the archive has no sound at 200 kHz. A piece counts if it holds 20 short sounds or more between 20 and 85 kHz at 8 times the middle of the envelope. On 27 and 29 that is so in 86% of the pieces from hours with a count of 6 or more and in 14% of those from hours without a mark (`fit`). These are candidates for clicks. No kind is named, and ships and shrimps can make them too.

R is the share of such pieces in the stretch over the share on the other days of the deployment, a day to either side and what the archive calls poor left out, with 95% from 2,000 draws of days.

| R | What we will say |
| --- | --- |
| above 0.5 with its whole range | **Short sounds go on.** These zeros are not silence |
| below 0.5 with its whole range | **The sound is emptier too.** Whether the recorder failed or the animals were gone, this cannot tell |
| anything else | We cannot tell |

Recorder 22 is the control: it was not in its place, so we expect its R below 0.5. If the whole range is not, we withhold what we would say of the others. We also give the change of the background in five bands from 1 to 80 kHz, without a verdict, and what R does in windows of the same five lengths in 27 and 29.

## Second question: do the quiet years stay?

Hours with and without a kind against the year, the hour and the day of the year, in a logistic model for each kind, for the deployments that the paper lists. The paper uses a smooth curve for the years. We give each year a value of its own, and the hour and the day two waves each. So this is a check of the pattern on the open table and not a repetition of their model. D is the value of 2014 or 2018 less that of 2016, with 95% from 400 draws of weeks within years, the same draws for all cuts of the table.

1. As the table stands. The paper names ten cases: pilot whales, rough-toothed dolphins and both beaked whales in 2014 and in 2018, the class of bottlenose dolphins and melon-headed whales in 2018, stenellids in 2014. If fewer than eight have a D below zero with the whole range, we say that we do not have the pattern of the paper.
2. Without the empty weeks of the quiet year, without those of 2016, and without any of the four stretches.

The 262 hours of recorder 16 are left out from the start.

A quiet year **stands** if the range of D without any of them stays below zero. If the range takes zero in, that is **inconclusive** and not "gone".

**What we expect: they stand.** The stretch of 2016 is a sixth of that year, more than those of 2014 and 2018. In 60 made-up tables with all years alike the empty weeks put D 0.10 too high and never made a quiet year ([made.txt](made.txt)). Without them the same model called 2014 or 2018 quieter than 2016 in 3% of the 120 cases and busier in 8%, where 2.5% each would be right, so its ranges are a little narrow.

## Third, a comparison without a guess

[gulf.py](gulf.py) sets two open tables of the same recorders in the Gulf of Mexico against each other. [Its output](gulf.txt) was there before this plan.

---

*The text above is as it was at commit `59c986b8df`, pushed on 28 December 2026 at 14:44:18 UTC.*

## After the counts

**Second question,** counted once at 14:44:25 UTC ([output](years.txt)). As the table stands, three of the ten cases have a D below zero with the whole range, seven are inconclusive. **So by the rule we do not have the pattern of the paper.** Without the empty weeks five of the ten stand, five are inconclusive and none turns round. The change of D lies between -0.41 and -0.02, always with a range that takes zero in.

**First question,** counted once at 14:58:42 UTC, after 2,488 pieces of sound had been read ([output](sound.txt)). **The control fails:** R of recorder 22 is 1.14 (1.05 to 1.21) and not below 0.5. So we withhold what we would say of the others. The numbers are 0.98 (0.69 to 1.33) for Hawaii 13, 1.20 (0.81 to 1.66) for 14, 0.58 (0.42 to 0.75) for 28 and 1.04 (0.84 to 1.26) for Kauai 5.

Recorder 22 has short sounds in 84% of the pieces on its other days, where the others have 33 to 63%. We should have asked of each recorder whether the counter tells its marked hours from its unmarked ones. We looked at this afterwards ([output](after.txt)). In unmarked hours short sounds are 2.6 and 4.6 times as frequent inside the stretches of 13 and 14 as on other days, and as frequent on 28. This was not planned, and such sounds need not be clicks that a marker would accept.

## Addendum: were the empty weeks searched at all?

*Written on 28 December 2026, about 15:40 UTC, before the labels of the seven stretches were opened.*

The labels behind the table are open as well ([Dryad 10.5061/dryad.8pk0p2npb](https://doi.org/10.5061/dryad.8pk0p2npb), read from the [copy on Zenodo](https://zenodo.org/records/6462487), CC0): one file for each deployment and class, with the start of every five-minute bin. Class 11 is noise of ships and echo sounders, and sperm whales. We tried [labels.py](labels.py) on Hawaii 15, which has no stretch: for four kinds the hours of the table are exactly the hours with a label, and class 11 is there on 149 of 149 days. So a week without any label of class 11 would be odd in a recording that was searched.

For each stretch we take the share of its days with a label of class 11, and the same share on the other days of the deployment, a day to either side left out.

| In the stretch | What we will say |
| --- | --- |
| at least half of the share on other days | **The weeks were searched.** The zeros are what the search gave, whatever the reason. A candidate then loses its ground and is taken off the list |
| less than a tenth of it | **No trace of a search.** Nothing of any class, not even noise, tells that these weeks were looked through |
| between | We cannot tell |

### Outcome of the addendum

*Correction, 28 December 2026: the line under the title of the addendum gives its time wrongly. It was made public at [15:25:39 UTC](https://github.com/lemonleks/whales2human/commit/98298a0dd6), before the count, and not at about 15:40.*

Counted once at 15:31:41 UTC on 28 December 2026 ([output](labels.txt)). By the rule there is **no trace of a search in all seven stretches.** The share of days with class 11 is 0 to 9% in them and 96 to 100% on the other days, the two days beside a stretch left out. This is a name for the outcome. That nobody looked it does not prove.

Afterwards we looked for all runs of hours without a label of any class ([output](runs.txt)). The seven stretches and the end of recorder 16 are the eight longest, and in six of the eight the labels do not come back before the recording ends. The [list](silences.csv) now goes by these hours and no longer by whole days.

### Not planned: five columns have slipped

While we compared the hours of the table with those of the labels, five columns for Hawaii Island and two for Manawai did not fit. [The evidence](evidence.md#five-columns-have-slipped) tells what we found. It touches both counts of this plan:

- **The second question** was counted on slipped columns. Mended ([output](again.txt)), four of the ten named cases have a D below zero with the whole range instead of three, and without the empty stretches seven instead of five. The answer by the rule stays as it was: we do not have the pattern of the paper on the table as it stands. The later count is not a planned one
- **The first question** used marked and unmarked hours of all kinds together. We did not count it again, since its control had failed
- The rule for the stretches is now applied to each recorder by itself. Before, the days on which 16 and 17 both ran were counted together. By itself recorder 16 has an eighth stretch, 24 March to 2 April 2014, after its good data had ended. It was kept apart from the start
