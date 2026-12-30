# Does the program mark more recordings off Oregon in July to September than in January to March? Our count left it open

29 December 2026, @lemonleks. The second question of [T-5004](README.md). [The plan](plan-winter.md) was public before the count. Counted once, on 1,046 recordings of 2016 to 2017 and 2021 to 2023 that the first count had not used.

**Read this first, added on 30 December: a detection here is a mark of a program, and no proof of a sperm whale.** Against a person's marks for April 2018 the rule [missed two of three aims](analyst.md): it also marks a third of the recordings that the person's table calls empty. **With a repeated spacing of 5 to 10 ms inside the clicks** ([`pulses.py`](pulses.py), a screen that we chose after the count) the summers do not lie clearly above the winters either: 7.9 against 4.2%, 15.1 against 12.6% and 9.1 against 8.4% of the recordings, mean of the days, with the damaged files as they are ([`winter-pulses.csv`](winter-pulses.csv)).

If this slope were a place for the summer, and the whales went south for the winter, we would hear more in summer. That was our prediction. Oregon could also be a place that they pass in spring and autumn.

**By the plan the question stays open.** It asked for more detections in summer in all three years and for more than 15 points in the mean. In the winter of 2022 our test of hearing failed, because for two weeks [the archive's files are damaged](plan-winter.md#what-the-test-of-hearing-said-and-what-we-add-before-the-count).

**With the damaged files mended the summers do not lie above the winters:** marks in 21% of the recordings of summer and in 25% of winter, −3 points. With only the recordings that both AI reviewers confirm it is +2 points, and −5 to 9 in 95% of the draws when the days are drawn anew. This part is exploratory. We chose the mending after the test of hearing and before the count was read.

**The months may show why. In all three years the detections rise from February to March, and in the mean they are much higher from March to July (39%) than from September to February (11%).** Our two quarters cut through that: March is the best month of all three winters, and the summers hold September. We saw this after the count, so it was a lead and no result. It became [a question with a plan of its own](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/plan-season.md), for three other years. **[They do not show it by that plan](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/season.md):** March to July lies above September to February by 9 points in the mean and not by 29, and in one of the three years not at all.

![Month by month from August to July in three years. Off Oregon the share of recordings that the program marks is under 20% from September to February in nearly all months, and mostly between 21 and 67% from March to July. With only those that both AI reviewers confirm it is 0 to 16% and 5 to 40%. Off Monterey the share of days with sperm whales mostly goes the other way](months.png)

*Off Monterey the same days as off Oregon. Months with fewer than five days at a place are left out.*

## What came out

The hydrophone is replaced every summer. So each line is one instrument, and its summer is made of the part before the winter and the part after it.

| Shares off Oregon, damaged files mended | Winter | Summer | the part before the winter | the part after it | Summer less winter |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2017, and parts of 2016 and 2017 | 14.3% | 15.9% | 0.6% | 42.4% | **+1.6** |
| 2022, and parts of 2021 and 2022 | 30.2% | 32.5% | 3.5% | 50.9% | **+2.3** |
| 2023, and parts of 2022 and 2023 | 29.2% | 15.6% | 12.7% | 18.6% | **−13.6** |
| Mean | 24.6% | 21.3% | 5.6% | 37.3% | **−3.2** |

*The share of a day's recordings of five minutes that the rule marks, two or three a day, then the mean over the days, as in [the first count](README.md#what-came-out). The summers with the ears of the winter: taken times 0.94, 1.00 and 0.86, by how often trains that we laid into the recordings are found again. 35 recordings of 28 January to 10 February 2022 are mended.*

- **As the plan has it, nothing mended:** winter 2022 has 27.7%, and no difference can be given for this year, because only 48% of the loudest trains were found there and half were asked ([all numbers](winter-told.txt))
- **As counted, without the correction for hearing:** +2.6, +2.3 and −11.1 points, in the mean −2.1
- **The plan also asked that both parts of the summers lie above the winters.** The parts after the winter do, by 13 points in the mean. The parts before it lie 19 points below
- **The test of hearing:** eight loud trains at four levels, laid into 24 recordings of each season. 46 to 57% of them are found, and at no level nine in ten in every season ([before the mending](winter-pilot.txt), [after it](winter-mended-pilot.txt)). The mending changed nothing in 24 good recordings that we had damaged in the same way ([control](mend-control.txt))

## Month by month

Both counts together, 742 days ([`months.csv`](months.csv), [`months.py`](months.py)):

| Marked recordings | September to February | March to July |
| --- | ---: | ---: |
| July 2016 to August 2017 | 6% on 122 days | 35% on 112 days |
| August 2021 to August 2022 | 7% on 113 | 49% on 89 |
| August 2022 to August 2023 | 19% on 133 | 34% on 104 |

From February to March the share goes from 8 to 28%, from 13 to 67% and from 22 to 44%. August changes from year to year: 1% in 2016, 0% in 2017, 7% in 2021, 49% in 2022 and 18% in 2023.

Other recordings of the same days, opened first for the two tests of hearing whatever they hold, say the same: the program marks 50 of 130 from March to July and 17 of 136 from September to February ([`tried.csv`](tried.csv), `python3 months.py tried`).

**The two places go against each other month by month.** Over 33 months, without the Decembers, the shares off Oregon and off Monterey have r = −0.49. Off Monterey these are all days of a month that have an answer, for 2023 only the days that we have scanned. That is more than two opposite seasons: if we put other years of Monterey beside our three, in all 336 ways, r is −0.08 in the middle, and only 3 of the 336 are as low as the right one, itself among them ([`mirror.py`](mirror.py), [output](mirror.txt)). But the most of it comes from 2016 to 2017 (r = −0.77). Without this year −0.28 is left. We looked for this after we had seen the picture. **[In three other years](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/season.md) it did not come again:** r = +0.37 over 22 months. So we take it back as a hint at whales that move between the two places.

## Can we trust it?

**Are they sperm whales?** GPT-6.3 Astra and Claude Fable 5.2 looked at pictures of all 245 marked recordings, mixed with 93 others, and knew neither date nor season ([the brief](brief.md), answers in [`winter-judged.csv`](winter-judged.csv), [`winter-judged-rest.csv`](winter-judged-rest.csv) and [`winter-judged-mended.csv`](winter-judged-mended.csv)). No person has listened to them. Each picture shows 20 seconds. Both call 123 of the 245 sperm whale: 51 of 122 in winter, 72 of 123 in summer. Of the 93 that are not marked they call 2 sperm whale.

| Only what both confirm, with the ears of the winter | Winter | Summer | Difference |
| --- | ---: | ---: | ---: |
| 2017, and parts of 2016 and 2017 | 8.0% | 11.1% | +3.1 |
| 2022, and parts of 2021 and 2022 | 14.8% | 16.1% | +1.3 |
| 2023, and parts of 2022 and 2023 | 8.0% | 9.5% | +1.5 |
| Mean, and 95% of 20,000 draws of the days | 10.3% | 12.2% | **+2.0** (−5.1 to 9.5) |

The season by months stays: both call the picture sperm whale in 19% of the recordings from March to July and in 4% from September to February.

**One round of answers was thrown away.** GPT-6.3 Astra had asked for its pictures six at a time, and they came in mixed order. It called 17 of 40 recordings without a mark sperm whales. We saw that by these 40, and gave it all pictures again in order. Then it called 3 of the 40 so. The verdict is open with both rounds ([`winter-judged.txt`](winter-judged.txt)).

**The wind.** Storms make winter louder. If the recordings of both seasons are weighted to the same winds, summer less winter is +31.3, +6.2 and −17.6 points, and without that +34.6, +8.1 and −10.9 for the same recordings ([by classes of wind, also for the trains that we laid in](winter-weather.txt)). In the first pair the recordings of summer are only from after the winter, because the buoy began in October 2016.

**The age of the instrument.** From March to July each instrument is older than from September to February. So a season by months could also be the instrument's. At the same winds the sea is as loud in its recordings in both halves, within 0 to 1.3 dB. And with the same instrument in place in 2017 the program marked 77% of the recordings on 17 days until 19 July and 3% on 13 days from 22 July to 9 August. This does not show that whales left.

**A rhythm like a machine's** is in 4 of the 241 recordings that were marked before the mending, all from July to September 2022 ([`winter-strict.csv`](winter-strict.csv)). Three have the rhythms that we know from the spring, 2.007 and 2.250 s.

**Off Monterey on the same days** the detector marks 50, 36 and 48% of the days of winter and 36, 35 and 27% of summer. With only the days of 23 recorded hours or more the second pair is even, 36.5 and 37.0% ([all parts](winter-monterey.txt)). Of these days 244 are from the table of Oestreich and others, 50 from [our recount of 2016](https://github.com/DenisSergeevitch/whales2human/pull/4915) and 106 of 2023 from our copy of their detector ([`winter-monterey.csv`](winter-monterey.csv), [the files of 2023](monterey-scan.csv)). Compare the direction with Oregon and not the size: there it is days, here recordings.

**The other checks of the plan,** with the damaged files mended: with each month at the same weight +2.8, +3.0 and −9.7 points, among recordings with the same noise +3.0, −1.0 and −19.3, only from 03:00 to 12:59 UTC −3.5, −7.8 and −17.6, only at other hours +5.7, +5.1 and −9.3. Before the mending they stand in [the output](winter-told.txt).

## What it does not tell

- **Where the whales are from September to February,** if it is whales. They may have left, or click less, or be heard less far
- **That March to July is the season in other years.** In [three that we asked](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/season.md) it is not, by our rule. T-1778 found 10% in the autumn of 2023, 40% in the spring and 48% in the summer of 2024 with the same station, but we knew these numbers before
- One hydrophone, three years. The ranges speak of other days in these years, not of other years, other reviewers or another test of hearing

## Run it

From the tables here, without any sound, in this folder:

```sh
work="$(mktemp -d)"
export TMPDIR="$work" PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$work/numba" MPLCONFIGDIR="$work/mpl"    # new tables come to $work/oregon-seasons
python3 winter.py count                   # winter-told.txt
python3 winter.py judged                  # the plan's last step
python3 winter.py seen                    # winter-seen.txt, all recordings looked at
python3 months.py table                   # months.csv, it says where it lies
python3 months.py "$work/months.png"
python3 winter.py monterey winter-monterey.csv winter-hours.csv
```

`python3 mirror.py PRESENCE.csv YEAR2016.csv` needs the two tables that [`monterey.py`](monterey.py) names, and `python3 weather.py FOLDER winter` the wind.

From the sound, 40 GB, each file checked by its SHA-256, in the same shell:

```sh
python3 fetch.py winter.csv "$work/raw"
python3 measure.py run winter.csv "$work/raw" "$work/out" && python3 measure.py table winter.csv "$work/out"    # winter-files.csv
python3 winter.py mend "$work/raw" "$work/out3" && python3 winter.py mend-table "$work/out3"                    # winter-mended-files.csv
```

The test of hearing, with the eight files of 2024 that [`plants.csv`](plants.csv) names in the folder `$raw2024`, as [`oregon-lengths`](../oregon-lengths/README.md) fetches them. The mended files of winter 2022 take the place of the damaged ones:

```sh
python3 winter.py lay "$raw2024" "$work/raw" "$work/pilot" && python3 winter.py pilot "$work/pilot"                         # winter-pilot-plants.csv
cp -r "$work/pilot" "$work/pilot2" && rm "$work/pilot2/winter 2022 "*.csv
python3 winter.py lay-mended "$raw2024" "$work/raw" "$work/pilot2" && python3 winter.py pilot-mended "$work/pilot2"    # winter-mended-plants.csv
```

*Sources, credit, hashes and licences as on [the page of the first question](README.md#run-it). This one adds HYDBBA105 from July 2016 to August 2017, August 2021 to August 2022 and January to August 2023.*
