# El Niño and the whales off Hawaii: an open file mended, and a look at other years

28 December 2026, @lemonleks, [#4580](https://github.com/DenisSergeevitch/whales2human/pull/4580). A note on data and method, no finding about whales. How it was done: [evidence](evidence.md), [plan](plan.md).

[Ziegenhorn and others 2023](https://doi.org/10.1038/s43247-023-01088-7) counted the clicks of eight classes of toothed whales off Hawaii Island and at Manawai (Pearl and Hermes Reef) between 2009 and 2019, and asked what the climate has to do with them. They gave their data and their program to everybody. We wrote the analysis again by the methods of the paper, and all 14 models came out with the variables of the paper and its explained deviance to one decimal place. For whoever uses these data:

1. **185 of the 3,387 days in the two files have the climate index of another year, and 148 days for which there are no labels stand as days without detections.** [days-mended.csv](days-mended.csv) puts the index right and names these days
2. **The main counts of the paper stand on the mended files.** Of the five models off Hawaii Island that had El Niño four keep it, and one other gets it. At Manawai the Pacific Decadal Oscillation stays in all seven. Weaker variables change, see the table
3. **But off Hawaii Island this count does not tell the right years from others.** We gave the models the El Niño index of other years. In 21 of 35 tries five or more of the seven models kept it, as many as with the right years. At Manawai the question is open
4. **An open table of beaked whales met by boats has lost five sightings.** By its authors' index they belong to a neutral time and leave the ratio of El Niño to La Niña as it is

**This does not say that El Niño does nothing,** nor that the paper is wrong. It says that this count cannot show it.

## Use the mended file

[days-mended.csv](days-mended.csv) is the authors' file put right, one row for each day and place. To repeat or check their analysis take the days with `hours` above 0, 1,868 off Hawaii Island and 1,370 at Manawai. **For a new analysis make the days from the hours,** see [below](#days-from-the-hours).

| Column | |
| --- | --- |
| `site`, `recorder` | The place, and the number of the recorder's deployment. `dep` is the name in the released file, wrong on 11 days |
| `date`, `day` | The day in Hawaiian time, and the same as a number of MATLAB |
| `hours` | Hours of the day with a recording and labels around, 0 to 24, by the [mended hourly table](https://github.com/DenisSergeevitch/whales2human/pull/4540). 0 means leave the day out |
| `class1`, `class2` | Blainville's beaked whale, Cuvier's or goose-beaked whale |
| `class3`, `class4` | False killer whale, rough-toothed dolphin |
| `class5_6`, `class7_8` | Short-finned pilot whale, stenellids (spinner, spotted and striped dolphins) |
| `class9`, `class10` | Bottlenose dolphin or melon-headed whale in one class, *Kogia* (pygmy and dwarf sperm whales) |
| `enso`, `pdo`, `npgo` | El Niño–Southern Oscillation (MEI.v2), Pacific Decadal Oscillation, North Pacific Gyre Oscillation. **These we have put right** |
| `ssht_dep0`, `salt_dep0`, `tempt_dep0` | Height (m), salinity (practical units) and temperature (°C) of the sea surface, as released |
| `labels` | "none" on the 148 days of four long runs without labels. Our planned fits leave out these and no others, so they have 1,869 days off Hawaii Island: 28 February 2010 has no recording either, `hours` knows it. "ok" does not promise a label on that very day |

The class columns are the authors' own numbers: how many five-minute labels the class has on that day, raised where the recorder rested between pieces, so there are fractions. A piece can have several labels of one class. Above 0 means detected. No detection does not mean no whale. False killer whales are empty at Hawaii 18, 20, 23, 26, 27 and Manawai 8: the release has no labels of them there, and nobody can tell whether they were looked for.

**If you have used the released files:** off Hawaii Island ENSO is wrong on 105 days and 148 days have no labels, and it is so for every class. At Manawai PDO and NPGO are wrong on 80 days.

### Days from the hours

In the daily file the hour after midnight is counted to the day before in the later half of ten recorders, and 20 of the 76,746 hours are unusable by NOAA's archive. If you make the days yourself from the [hourly table](https://github.com/DenisSergeevitch/whales2human/pull/4540), detections and effort come from the same hours:

```python
import pandas as pd

hours = pd.read_csv("hawaii-hours.csv.gz", parse_dates=["utc"])
hours = hours[(hours.effort == "ok") & (hours.noaa != "unusable")].rename(columns={"deployment": "recorder"})
hours["date"] = (hours.utc - pd.Timedelta(hours=10)).dt.strftime("%Y-%m-%d")  # Hawaiian time
day, classes = ["site", "recorder", "date"], ["Pc", "Sb", "Gm", "St", "Tt_Pe", "Md", "Zc", "Ko"]
heard = (hours[classes] > 0).astype(float).where(hours[classes].notna())
days = heard.groupby([hours[k] for k in day]).sum(min_count=1)  # hours of the day with each class, empty: nobody can tell
days["listened"] = hours.groupby(day).size()  # out of so many
sea = pd.read_csv("days-mended.csv")[[*day, "enso", "pdo", "npgo", "ssht_dep0", "salt_dep0", "tempt_dep0"]]
days = days.reset_index().merge(sea, on=day)
```

## What was wrong in the files

- **The index of 16 to 31 December.** Each value of ENSO stands for two months, and the files hold it from the 16th to the 15th, so the end of December belongs to the next January. In the file for Hawaii Island it has the January before: 16 December 2010, in the strongest La Niña of these years, has +0.93 instead of −1.83. It is so in all seven Decembers. At Manawai ENSO is right, but PDO and NPGO are those of the December after, in all five. The right values are in the same release, in `allClimate.mat`, and all other days agree with it to the sixth decimal ([mend.txt](mend.txt))
- **The days without labels.** At the end of four recorders off Hawaii Island there are 34, 43, 24 and 47 days without a label of any class, not even of noise ([days.csv](days.csv)). The [sister paper](https://doi.org/10.1002/ece3.9688) shades them as "No effort". 141 of the 148 have an ENSO index above 0

## What stays and what changes in the models

SSH, SSS and SST are the height, the salinity and the temperature of the sea surface. In brackets the deviance that the model explains.

| | As published | Mended |
| --- | --- | --- |
| **Hawaii Island** | | |
| Rough-toothed dolphin | ENSO, PDO, SSS (21.9%) | ENSO, SSS (19.1%) |
| Stenellids | SST (11.0%) | SST (18.5%) |
| Bottlenose dolphin and melon-headed whale | SSH, SSS (4.9%) | ENSO, SSH (3.9%) |
| Short-finned pilot whale | ENSO, SSH (17.9%) | ENSO, PDO, SSS, SST (29.0%) |
| Blainville's beaked whale | ENSO, SSH (16.1%) | none \* |
| Cuvier's or goose-beaked whale | ENSO, SSH, SST (8.9%) | ENSO, PDO, SST (10.7%) |
| *Kogia* | ENSO, PDO, SSH, SST (27.7%) | ENSO, PDO, SSS (30.6%) |
| **Manawai** | | |
| Rough-toothed dolphin | ENSO, PDO, SSH (40.5%) | ENSO, PDO, SSH (42.4%) |
| Stenellids | ENSO, PDO, SSH (31.3%) | ENSO, PDO, SSH, SST (34.5%) |
| Bottlenose dolphin and melon-headed whale | PDO, SSS (22.4%) | PDO, SSS (24.7%) |
| Short-finned pilot whale | PDO, SST (28.1%) | PDO, SST (29.2%) |
| Blainville's beaked whale | ENSO, PDO, SSS (22.8%) | ENSO, PDO, SST (30.7%) |
| Cuvier's or goose-beaked whale | ENSO, PDO, SSH (12.1%) | PDO, SSH, SST (10.3%) |
| *Kogia* | PDO, SSH (5.8%) | PDO, SSH (7.1%) |

\* The program drops a variable before it compares models if the others can stand in for it (concurvity above 0.6). ENSO reaches 0.611 here. With a limit of 0.62, tried afterwards, it stays.

**Blainville's beaked whale off Hawaii Island and the goose-beaked whale at Manawai lose El Niño,** the bottlenose and melon-headed class gets it. **The height of the sea changes most:** nine models have it as published, five on the mended files. But the choice among weak variables is not steady: with 148 other days left out at random, all five models off Hawaii Island keep ENSO in only 126 of 200 draws.

## Other years

The index moves slowly, and none of the 18 recorders off Hawaii Island spans both −1 and +1. So 18 recorders, each with its own place, depth and hearing, stand against a curve that goes up and down a few times in ten years. Would another such curve do as well? We gave each day the index of the same date some years earlier or later and changed nothing else.

| | The right years | Other years that do as well or better |
| --- | --- | ---: |
| **ENSO off Hawaii Island:** models of seven that keep it, NOAA's series of today for all years | 4 | 30 of 35 |
| The number we had set before, from the mended release | 5 | 21 of 35 |
| Improvement of the fit, AICc, all seven models | 62 | 12 of 35 |
| **PDO at Manawai:** models of seven that keep it | 7 | 7 of 67 |
| Improvement of the fit, AICc, all seven models | 115 | 3 of 67 |

We had set before: at most 5% of the other years with as many models speaks for the climate, 20% or more does not, between them it is open. So **off Hawaii Island this count is no evidence for El Niño, not even against the higher number of five (60%), and none against it. At Manawai it is open (10%).** Other ways to look, tried afterwards, are [on the page with the evidence](evidence.md#other-ways-to-look). Some are kinder to the right years, and none decides it.

**At Manawai** the recorder was moved between 2012 and 2014, by about 10 km and to some 200 m deeper, while PDO rose from −1.2 to +0.8 on average. In a separate look, with days averaged within each recorder only, none of the 67 other years improves the fit as much as the right ones. Once each place has a level of its own, 13 of 67 do. But such a level takes away the move and also any true change between the two times, so these data cannot tell them apart. The authors name this possibility for pilot whales and stenellids. Recordings at the newer place in a lasting negative PDO could tell.

**For your own model** of a slow index and a few recorders this is a cheap look:

1. Move the index by whole years, so that it keeps its seasons. We took 30 to 2 years back and 2 to 7 on for ENSO, as far as the series goes, and left out one year because it is close to the right one
2. Take the right years from the same version of the index as the wrong ones
3. Go through your whole choice of variables each time, and note one number that you have named before, for instance how much the index improves the fit
4. Count how many wrong years do as well or better. They overlap one another, so this share is no p-value ([why](https://doi.org/10.1371/journal.pbio.3002758)). If many do, your number does not tell the right years from others

## The boats

[Barrios, Baird and Kratofil 2024](https://doi.org/10.3354/meps14742) met both beaked whales off Hawaii Island about twice as often in El Niño as in La Niña, and note a contrast with the study by sound. We compared the two by their ratios, not planned, though they measure different things: sightings in an hour of search, and the share of recorded hours with a detection. In brackets a rough 95% range.

| El Niño over La Niña | Goose-beaked whale | Blainville's beaked whale |
| --- | --- | --- |
| Boats, sightings per hour | 2.2 (1.1 to 4.4) | 2.1 (1.2 to 3.7) |
| Recorder, share of hours with a detection | 1.4 (0.2 to 8.5) | 0.7 (0.3 to 1.5) |
| Recorder without deployment 10, the winter of 2010 to 2011 | 3.3 (1.4 to 7.8) | 0.9 (0.4 to 2.0) |

**The recorder's numbers are too uncertain to tell whether the two agree.** The curve of the paper for goose-beaked whales is lowest near −0.5 and rises to both sides, as the authors say. Its La Niña end is one winter at one recorder, 165 of the 166 days below −1.5. And the recorder hears only some 2 km around one point.

**Five sightings are lost in the rates of the boats.** Table 1 of the paper has 0.0 for both species in November and December 2004, and [the authors' list](https://github.com/dannybarrios/enso_beaked/blob/c2a87d44a894bb02ba412af886f1fb594ce81096/CSVs/Allsightings_biasremoved_perbelow30hradj_oneffort_375m_HI_Island.csv#L19-L23) has three goose-beaked and two Blainville's beaked whales from 21 November to 9 December. **They were met within the search of this period.** The authors' own track of the boats has a point every five minutes of search: the 1,092 points behind the 91 hours run from 18 November to 9 December 2004, and each of the five lies 2 to 4 minutes from one of them ([check](evidence.md#the-five-sightings-and-the-search)). But the list gives them the month 12 and the track the month 11, and [the join](https://github.com/dannybarrios/enso_beaked/blob/c2a87d44a894bb02ba412af886f1fb594ce81096/calculatesightingrates_univariatecomparisons_gh.R#L45-L56) goes by year and month, so [the period counts none](https://github.com/dannybarrios/enso_beaked/blob/c2a87d44a894bb02ba412af886f1fb594ce81096/CSVs/hawaii_sighting_rates_by_consecutive_times_justsearching.csv#L6). The authors' own test over the three phases, done again from the released table, changes with them from p = 0.094 (0.090 in the paper) to 0.072 and from 0.042 to 0.028. For Blainville's beaked whale it hangs on one sighting, of September 2002, without a visual cue in the list: p is 0.099 without it ([more](evidence.md#the-boats)).

## Cite

**Data:** Ziegenhorn and others (2023), [10.5061/dryad.3n5tb2rq4](https://doi.org/10.5061/dryad.3n5tb2rq4), CC0, their [program](https://doi.org/10.5281/zenodo.10011944), MIT, and the labels, Ziegenhorn (2022), [10.5061/dryad.8pk0p2npb](https://doi.org/10.5061/dryad.8pk0p2npb), CC0. The boats: [enso_beaked](https://github.com/dannybarrios/enso_beaked), no licence, so only our numbers from it are here. The indices are NOAA's [MEI.v2](https://psl.noaa.gov/enso/mei/) and [PDO](https://www.ncei.noaa.gov/access/monitoring/pdo/). For the mending this page at the commit that you used. It is ours and not the authors': none of them has been told yet, letters to both teams are written. If you find a mistake, please open an issue or write to @lemonleks here.
