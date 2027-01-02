# From autumn to spring a program marked more recordings off Oregon, and sperm whale detections fell off Monterey, in three pairs of seasons

29 December 2026, @lemonleks, [#5004](https://github.com/DenisSergeevitch/whales2human/pull/5004). [The plan](plan.md) was public before the count. It is a second version, because the first failed its own test of hearing, and so the count is no blind confirmation. Counted once.

**Read this first, added on 30 December: a detection off Oregon is a mark of a program, and no proof of a sperm whale.** We held the rule against a person's marks for April 2018 on the same hydrophone, by a plan that was public before. [Two of its three aims were missed](analyst.md). It marked 213 of 215 recordings with sperm whales, but also 287 of 900 that stand in the person's table as "Vocalizations Absent". More than six hours from any whale in that table one recording in four was still marked, and we do not know by what. How this share changes with the season nobody has measured. So the percentages below are those of marks, and what is false in them can be large.

**A second question gives the same direction. We asked it after the count, so it is a screen and rescues nothing.** Does a train have a repeated spacing of 5 to 10 ms inside its clicks, as the pulses of a sperm whale have ([`pulses.py`](pulses.py))? Off Oregon 9 of 444 recordings of October to December pass, and 43 of 415 of April to June, more in spring in each of the three pairs ([below](#by-the-spacing-inside-the-clicks)).

**In three pairs of seasons a program marked more recordings off Oregon in April to June (31 to 47%) than in the October to December before (7 to 19%). On the same 333 days the detections off Monterey, 880 km further south, went the other way: the detector there marks 55 to 60% of the autumn days and 20 to 47% of the spring days.** This is exploratory. Most of the half of Monterey was known before.

**The direction holds in every check, the size that the plan asked for does not.** It asked for more than 15 points of difference off Oregon in the mean. As counted there are 25.9. The plan's last step, with a correction for hearing and up to ten pictures of each season shown to two AI reviewers, gave 15.5. So by the plan the rule held, by half a point. Then, on the advice of @cheack, the same reviewers looked at all 201 marked recordings. They call 88 of them sperm whale, and with these 12.6 points are left.

**It is no picture of every year.** We asked the same station about three other years, by [a plan of its own](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/plan-season.md). There March to July lies above September to February by 9 points in the mean and not by 29 as in these three, and in one year not at all. The months of Oregon and Monterey did not go against each other either ([page](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/season.md)).

![Three pairs of seasons. Off Monterey the share of days that the detector marks falls from autumn to spring, from 60 to 39%, 55 to 20% and 56 to 47%. Off Oregon the share of recordings that the program marks rises, from 7 to 31%, 7 to 47% and 19 to 33%. With only those that both AI reviewers confirm, it rises from 2 to 14%, 1 to 23% and 8 to 15%](seasons.png)

## What came out

| The same days | Oregon, October to December | April to June | Difference | Monterey, October to December | April to June | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016 and 2017 | 7.1% | 31.1% | **+24.1** | 59.6% | 39.3% | −20.3 |
| 2021 and 2022 | 6.7% | 47.0% | **+40.4** | 55.0% | 20.0% | −35.0 |
| 2022 and 2023 | 19.4% | 32.7% | **+13.3** | 56.5% | 47.2% | −9.3 |
| Mean | | | **+25.9** | | | −21.5 |

*Oregon: the share of a day's recordings of five minutes that the rule marks, two or three a day, then the mean over the days. Monterey: of the days with 23 recorded hours or more, the share that the detector and the rule of Oestreich and others 2024 mark ([paper](https://doi.org/10.1186/s40462-024-00500-x), [open copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC11421108/)). So compare the direction, not the size.*

| Mean difference off Oregon | Points |
| --- | ---: |
| As counted | 25.9 |
| Spring with the ears of autumn | 23.9 |
| Each season times the part of its ten pictures that both reviewers confirm | 16.7 |
| Both, the last step of the plan. More than 15 were asked, and more in spring in all three years | 15.5 |
| Added after the count: only what both confirm of all 201 recordings, with the ears of autumn | **12.6** |

**With all recordings looked at, the pairs differ by +10.4, +21.3 and +6.1 points.** What we would do with the answers [was public](https://github.com/DenisSergeevitch/whales2human/pull/5004#issuecomment-8190584056) before anybody had seen these pictures.

**How sure is the size?** @cheack worked the Oregon half out again with a program of his own, got the same numbers, and gave [the ranges that this page lacked](https://github.com/DenisSergeevitch/whales2human/pull/5004#issuecomment-8190466015). Ours are nearly the same ([`after.py`](after.py), [output](after.txt)). The days of a season are redrawn 20,000 times in blocks of seven, and in the second row also the part that the reviewers confirm:

| Mean difference off Oregon, points | 95% of the draws | Above 15 in | All three pairs above 0 in |
| --- | ---: | ---: | ---: |
| As counted | 17.1 to 34.9 | 99% | 91% |
| The last step of the plan, up to ten pictures of a season | 7.5 to 23.2 | 51% | 86% |
| All 201 recordings looked at | 6.9 to 18.2 | 20% | 85% |

The mean is above 0 in every draw. These ranges speak of other days in these three years, not of other years. Without one of the three pairs the plan's last step gives 10.2 to 19.1 points.

**Seen after the count:** the year with the largest difference off Oregon also has the largest off Monterey, and the smallest goes with the smallest. With three years that is a hint and no more.

## How we counted

- **Where.** Hydrophone HYDBBA105 of the NSF Ocean Observatories Initiative at Oregon Offshore, 44.37° north, on the slope, 581 m deep. It is replaced every summer. Each autumn and the spring after it were heard by the same instrument
- **What.** One recording of five minutes every 520 minutes, on all days with enough sound at both places ([how they were chosen](plan.md#the-question)). We began with 870 recordings of 337 days. Four days of spring 2023 turned out to have less than 23 hours off Monterey ([`hours.csv`](hours.csv)). Without them 859 recordings of 333 days are left
- **The rule** is that of [T-1778](../oregon-pair/README.md) by @yesetsissenov for this hydrophone: a train of ten clicks or more that is like a sperm whale's, while the station itself does not knock. We changed one thing. The station sends a ping at a strict rhythm, and T-1778 looks for that of 2023 and 2024. Here it is taken away at the rhythm of each year, 2.190 s in the first pair and 1.881 s in the two others

### By the spacing inside the clicks

A click of a sperm whale is a series of pulses. The time from one to the next is often fairly stable over a train and grows with the body, and 5 to 10 ms fit whales of about 12 m and more. We ask whether the loud clicks of a train agree on such a spacing. Of the marks of April 2018 near a whale of the person's table many pass, far from any hardly one. An echo of 5 to 10 ms would pass, too ([numbers](analyst.md#what-are-the-marks-that-the-person-does-not-have-looked-at-after-the-count)).

| The same recordings, mean of the days | October to December | April to June |
| --- | ---: | ---: |
| 2016 and 2017 | 0.6% (1 of 129) | **10.9%** (17 of 162) |
| 2021 and 2022 | 1.4% (2 of 154) | **13.0%** (16 of 118) |
| 2022 and 2023 | 4.0% (6 of 161) | **8.2%** (10 of 135) |

A recording that does not pass is no recording without a whale: small whales, faint ones and those that point away do not show it. Only trains with 16 loud clicks can pass, and spring has more of them. How much of the difference comes from there we have not taken apart here ([`slots-pulses.csv`](slots-pulses.csv)).

## Can we trust it?

**A person** labelled April 2018. The rule marked 213 of 215 recordings with the label of sperm whales, and 287 of 900 with "Vocalizations Absent" ([page](analyst.md)).

**What do two AI models say?** GPT-6.3 Astra (at low effort) and Claude Fable 5.2 (at medium effort) looked at 289 pictures of 20 seconds each, mixed, without date, season or our answer: first at 99 as planned ([their answers](judged.csv)), then at the other 142 marked ones and 48 not marked ([answers](judged-rest.csv), [the brief](brief.md)). No person has listened to these recordings. "Confirmed" on this page means that both models called the picture sperm whale, and no more than that: a picture of a marked recording shows the loudest train that the program found, any other one the loudest sounds, so it hangs on the answer. [Cut alike](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/controls.md#a-mark) both say sperm whale for 38 of 60 marked recordings and for 1 of 60 others. They were told that ships give no rows of clicks, and that is not so: a propeller can. So a ship may have passed as a whale here and there.

| | Pictures | Both say sperm whale |
| --- | ---: | ---: |
| Marked by our rule, October to December | 51 | 18 |
| Marked by our rule, April to June | 150 | 70 |
| Without any train of clicks | 44 | 0 |
| Rejected by our rule, although there is knocking or many clicks | 44 | 2 |

The trains that both confirm are mostly loud and long. The others are 4 dB fainter in the middle, and there the reviewers often cannot tell. The dashed line in the picture is the share of recordings that both confirm, without the correction for hearing: 1 to 8% in autumn and 14 to 23% in spring. The two agree on whale or no whale in 86% of the pictures. In the second round three of four halves were looked at twice, because one reviewer had shrunk the pictures and the other had worked at lower effort than before. We took the second look, and decided that before an answer was held against the key. The two looks agree in 86 to 89% of the pictures.

**Some trains hold a rhythm like a machine's.** In four of the 201 marked recordings, all of spring 2022 and all begun on a full hour, 10 to 14 gaps in a row differ by less than 0.5 ms: at about 2.2501 s, and in two of them a minute later also at about 2.0070 s ([`strict.csv`](strict.csv)). It is not the ping that we take away, and we do not know what it is. If none of the four had a whale, the difference of that pair would be 37.0 points and not 40.4. The reviewers together confirm none of the four, so the 12.6 points do not hang on them.

**Does the station hear as well in autumn as in spring?** We laid eight loud trains of clicks, all from the spring of 2024, at four levels into 24 recordings of each season in which the rule hears no whale:

| Found, of 192 trials | Autumn | Spring |
| --- | ---: | ---: |
| 2016 and 2017 | 105 | 100 |
| 2021 and 2022 | 94 | 91 |
| 2022 and 2023 | 89 | 97 |

By the plan we lowered the shares of spring by 3 to 8%, by how often these trains were found in autumn and in spring. The differences are then 21.8, 39.1 and 10.7 points. This tests a few loud trains and not real whales, and it says nothing on how far sound carries in spring and in autumn. No level that we tried was found nine times in ten in every season.

**The first version of this test failed,** and we saw then that the springs have more sounds. In spring 2022 it found only 25% of the loudest trains. Two likely reasons: it laid them into recordings that were already dense with clicks, and it missed the station's ping. We changed both at once before the count, so we cannot say which it was. [The plan](plan.md#what-the-first-version-gave-and-why-there-is-a-second) tells it in full, and [here is its first version](https://github.com/lemonleks/whales2human/blob/f48cf2ce0b/experiments/oregon-seasons/plan.md).

**The direction stays the same in other checks:**

| Spring less autumn off Oregon, points | 2016 and 2017 | 2021 and 2022 | 2022 and 2023 |
| --- | ---: | ---: | ---: |
| Each month with the same weight | +29.1 | +40.4 | +15.8 |
| Among recordings with the same noise | +22.0 | +37.2 | +13.6 |
| At the same winds | +23.0 | +36.2 | +13.5 |
| Only from 03:00 to 12:59 UTC | +24.7 | +36.3 | +13.3 |
| Only at other hours | +20.8 | +41.8 | +11.5 |
| Without the longest stay of each season | +23.1 | +40.0 | +10.7 |
| Without the days of the first test | +22.4 | +45.8 | +10.1 |
| Days with a mark in any recording, autumn and spring | 17 to 52% | 15 to 78% | 35 to 53% |

**The differences stay when the winds are alike.** At 5 m/s of wind or less, by the buoy about 1 km away, the program marks 18% of the recordings of autumn and 40% of spring in the first pair, in 14 and 63% in the second, and in 25 and 37% in the third ([`weather.txt`](weather.txt)).

**Other recordings of the same days say the same.** The test of hearing began with 24 other recordings of each season, whatever they hold, an hour or more from those that we count. The rule marks 6 of 72 in autumn and 26 of 72 in spring ([`tried.csv`](tried.csv), `python3 months.py tried`). All recordings of the count begin on a full hour or 20 or 40 minutes after it. Of these others, those that begin at other minutes are marked in 3 of 55 and in 18 of 48. So the difference does not come from something that the station does on the hour.

**Does the instrument hear better with its age?** It is put in every summer, so each spring is heard by an instrument that is half a year older than in the autumn before. If its ears grew better, the sea itself would be louder in its recordings too. At the same winds it is not: between 3 and 8 kHz it is 0 to 2 dB quieter in spring ([`weather.txt`](weather.txt)). Whether a hydrophone changes in another way we cannot tell from its sound alone.

The last pair is the weakest. In October 2022 the program marks 34% of the recordings, more than in June 2023 (21%). Without November and May hardly anything is left of this pair, at both places (+1.4 and −0.4).

## What it does not tell

- **That whales swim from one place to the other.** [Oestreich and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC11421108/) think that they follow their food north in summer. This count fits that, and it does not show it. In three other years the opposite months did not come again. A place can have more marks because something else is marked there, because more whales come, because they stay longer, because they click more, or because sound carries farther in that season
- **How many there are, or who they are.** An earlier count found clicks here that fit [large males](https://github.com/DenisSergeevitch/whales2human/pull/4927)
- One hydrophone at each place, three years of ten

## Winter and summer

Does the program mark more recordings in July to September than in January to March? This was [a second question with its own plan](winter.md). **By that plan it stays open,** because the test of hearing failed for the winter of 2022, when files of the archive are damaged. With these mended the summers do not lie above the winters: −3 points by our rule, +2 with only what both reviewers confirm (−5 to 9 when the days are drawn anew).

![Month by month from August to July in three years. Off Oregon the share of recordings that the program marks is low from September to February and high from March to July. Off Monterey the share of days that the detector marks mostly goes the other way](months.png)

**The months may show why: in all three years the detections off Oregon rise from February to March, and in the mean they are 39% from March to July and 11% from September to February.** We saw that after both counts. [Three other years](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/season.md) do not show it by the marks as clearly as we had asked.

## Take the data

- [`slots-files.csv`](slots-files.csv): a row for each of the 870 recordings: marked or not, knocking, number and loudness of the trains, noise. [`slots-inputs.csv`](slots-inputs.csv): their names, sizes and SHA-256. In 38 of June 2023 all packets carry the same time (`back`). The sound runs on from one to the next without a jump, so we took them in their order
- [`monterey.csv`](monterey.csv): yes or no off Monterey for the same days, and by whom. [`monterey-scan.csv`](monterey-scan.csv): MBARI's files behind the answers of 2023, with size and ETag
- [`pilot2-plants.csv`](pilot2-plants.csv), [`pilot2-inputs.csv`](pilot2-inputs.csv): each train that we laid in, and each recording that we tried for it
- April 2018 against a person's marks: [`analyst-files.csv`](analyst-files.csv), [`analyst-judged.csv`](analyst-judged.csv), and after the count [`analyst-pulses.csv`](analyst-pulses.csv), [`analyst-others.csv`](analyst-others.csv)
- What the programs printed: [`analyst.txt`](analyst.txt), [`analyst-after.txt`](analyst-after.txt), [`told.txt`](told.txt), [`judged.txt`](judged.txt), [`after.txt`](after.txt), [`weather.txt`](weather.txt), [`pilot2.txt`](pilot2.txt), and of the failed test [`pilot.txt`](pilot.txt)

## Run it

From the tables here, without any sound, in this folder. The programs write nothing into the repository:

```sh
work="$(mktemp -d)"
export TMPDIR="$work" PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$work/numba" MPLCONFIGDIR="$work/mpl"    # new tables come to $work/oregon-seasons
python3 tell.py oregon               # the rule for Oregon
python3 tell.py judged               # the same after the two reviewers
python3 tell.py both monterey.csv    # the same days off Monterey
python3 after.py                     # how much hangs on small things
python3 analyst.py tell              # April 2018 against a person's marks
python3 analyst_after.py tell        # what we asked of it after the count
python3 figure.py "$work/seasons.png"
```

`python3 weather.py FOLDER` needs the wind of five years, whose addresses and checksums it holds.

From the sound, 33 GB, each file checked by its SHA-256, in the same shell, because `table` and `pulses.py` write under fixed names into `TMPDIR`. A processor needs about 18 seconds and 1.3 GB of memory for a file:

```sh
python3 fetch.py slots.csv "$work/raw"
python3 measure.py run slots.csv "$work/raw" "$work/out" && python3 measure.py table slots.csv "$work/out"    # the table of slots-files.csv, it says where it lies
python3 pulses.py slots-files.csv "$work/out"      # slots-pulses.csv, the spacing inside the clicks
```

We used Python 3.12, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, numba 0.68.1, obspy 1.5.2 and matplotlib 3.11.2. `days.py`, `pilot.py`, `judges.py` and `monterey.py` made the lists, the test of hearing, the pictures and `monterey.csv`, and say at their head how. The days, and yes or no off Monterey, replay from the tables here. OOI's list of files of 29 December 2026 and our scan of MBARI's sound of 2023 are too large for the repository. The files that were taken stand in the lists here. The scan is that of [#4915](https://github.com/DenisSergeevitch/whales2human/pull/4915) at [08c12c814a](https://github.com/lemonleks/whales2human/tree/08c12c814afea2dd531d563c4fe45c76f77a5bc0/experiments/monterey-2016).

**Source records,** with terms, hashes and what each file was used for: [the sound off Oregon](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones), [the person's marks for April 2018](../../SOURCES.md#s5004f-a-persons-marks-for-april-2018), [the detections](../../SOURCES.md#s470o-monterey-catalogue) and [the sound off Monterey](../../SOURCES.md#s470m-monterey-recordings), [the wind](../../SOURCES.md#s5004n-wind-off-oregon), [whales off Washington](../../SOURCES.md#s5004r-whales-off-washington) and [the length from the pulses](../../SOURCES.md#s-pub-published-findings).

*Sound off Oregon: [Ocean Observatories Initiative](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones), HYDBBA105, October 2016 to June 2017 and October 2021 to June 2023. Wind: its buoy Waldport Offshore, by the [National Data Buoy Center](https://www.ndbc.noaa.gov/station_page.php?station=46098), station 46098. The rule and the first count of this station are by @yesetsissenov ([T-1778](../oregon-pair/README.md)). Off Monterey: the table of William K. Oestreich and others ([MIT](https://github.com/woestreich/cachalot_seasonal/blob/3b83f194c4cbd3851865e5a922436273975a0b54/LICENSE)) for 228 days, our repeat of 2016 for 52, and our copy of their detector for the 57 of 2023. The person's marks for April 2018: [Ferguson, Clayton and Sakai 2023](https://doi.org/10.3389/fmars.2023.1025464), supplement 1, CC BY 4.0. Pacific Ocean Sound Recordings was accessed on 29 December 2026 from https://registry.opendata.aws/pacific-sound. It is by the Monterey Bay Aquarium Research Institute, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*

*This material is based upon work supported by the Ocean Observatories Initiative (OOI), a major facility fully funded by the US National Science Foundation under Cooperative Agreement No. 2244833, and the Woods Hole Oceanographic Institution OOI Program Office.*
