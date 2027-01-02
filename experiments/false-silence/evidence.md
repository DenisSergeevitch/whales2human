# How we know: the open table of clicks off Hawaii against its labels

The evidence behind [the mended table](README.md), 28 December 2026, @lemonleks, [#4540](https://github.com/DenisSergeevitch/whales2human/pull/4540).

## Five columns have slipped

A mark is one class in one hour. Of 24 columns 15 have marks at exactly the hours with a label, among them all 21,308 hours of the stenellids off Hawaii Island. Two more lack one and eight hours. Seven are out of step ([columns.txt](columns.txt)):

| Class | Marks | Without a label | Deployments without a file | Hours that differ after moving back |
| --- | ---: | ---: | --- | ---: |
| **Hawaii Island** | | | | |
| False killer whale (Pc) | 160 | 110 | 13, 18, 20, 23, 25, 26, 27 | 0 |
| Rough-toothed dolphin (Sb) | 1,395 | 329 | 25 | 0 |
| Bottlenose dolphin and melon-headed whale (Tt_Pe) | 796 | 205 | 25 | 0 |
| Goose-beaked or Cuvier's beaked whale (Zc) | 244 | 154 | 3, 25 | 0 |
| *Kogia* (Ko) | 2,043 | 431 | 25 | 0 |
| **Manawai** | | | | |
| False killer whale | 108 | 54 | 8 | 0 |
| *Kogia* | 165 | 3 | 11 | 0 |

**What happened, as far as the numbers tell.** The labels lie in one file for each deployment and class, and some deployments have no file for a class. The columns look as if joined in the order of the file names, with such a deployment passed over instead of filled with zeros. Then everything after it moves up by the hours of that deployment, 1,701 for Hawaii 25. If the counts are moved back by these hours, each lands on an hour with a label, and no labelled hour stays empty. The counts belong 54 days to almost four years away, in the middle 72 days. We have not seen the author's program.

**An example to look up.** `Hawaii_allCounts.csv` has 6 for rough-toothed dolphins in line 50,725, which is 24 June 2017, 07:00 universal time, and 0 in line 52,426, 4 September, 07:00. The six labels in `Hawaii_K_26_cbins_class4.mat` lie in the second hour. The lines are 1,701 apart, and there is no `Hawaii_K_25_cbins_class4.mat`.

**The sound agrees with the labels** ([clicks.py](clicks.py), [clicks.txt](clicks.txt)). The files of the labels give the time of every click. We drew ten moved hours of each class at random, among those with sound at both times in [NOAA's archive](https://doi.org/10.25921/69ge-bc95), and took the densest ten seconds of each. Of 3,183 clicks that both pieces of sound cover, 77% have a sharp sound at the time of the label and 6% at the time of the table, by class 68 to 90% against 5 to 8%. In 49 of the 50 hours there are more at the time of the label. This tests the clock and not which animal clicked.

**The author's own daily counts come out of the mended hours** ([daily.txt](daily.txt)). The data of [the later study on climate](https://doi.org/10.1038/s43247-023-01088-7), released in October 2023, have the same classes by day ([Dryad 10.5061/dryad.3n5tb2rq4](https://doi.org/10.5061/dryad.3n5tb2rq4)): 3,387 days off Hawaii Island and Manawai, eight classes, 27,096 numbers. We summed the hours by day of Hawaiian time, and took 24 March to 3 April 2014 for recorder 17, whose counts they are. From the mended hours 766 numbers came out different, and all of them for one reason. In the later half of ten recorders the daily file has the hour after midnight in the day before, perhaps by the rounding of the clock. With that hour counted the same way **not one of the 27,096 differs** by more than 0.05, which is rounding. From the released hours 1,126 do. So the author had the hours right, and the slip is in the released hourly file alone.

**The sun agrees too.** [T-2808](../../theories/current/table-clocks.md) by @NikitaZhidkov read the clock of this table from the classes that click at night. It found 9.80 hours behind universal time and called it Hawaiian time, 10 hours behind. Two of its columns had slipped. Mended, its program says 9.97 ([sun.txt](sun.txt)).

**What the slip does** ([picture](before-after.svg), [effect.txt](effect.txt)):

- From July 2017 on 69% of the marks of bottlenose dolphins and melon-headed whales lie between 18:00 and 6:00 Hawaiian time in the table, and 94% once they are moved back, as in the years before. Rough-toothed dolphins 75 and 89% in the same span
- In the table false killer whales have their highest share of hours in 2016 and no mark in 2019. Moved back, 2018 and 2019 have the highest shares, 0.7 and 0.8% of the hours of recorders with a file of this class, and no recorder of 2017 has one. Goose-beaked whales are marked in 0.6% of the hours of 2018 in the table, and in 0.2% moved back

**The paper** of the same author ([Ziegenhorn and others 2023](https://doi.org/10.1002/ece3.9688)) gives in Table 3 how many hours with a class went into the models. For its deployments, and with the first row of each hour that stands twice, the labels give all 22 numbers exactly and fit both "<100". The table differs from five of the numbers and from one "<100", for instance with 1,508 hours of *Kogia* off Hawaii Island against 1,612. This does not tell which times went into the models.

**The US east coast.** We found no comparable displacement in the table [S2760C](../../SOURCES.md#s2760c-toothed-whales-of-the-western-north-atlantic) of the same laboratory. 99.4 to 100% of its marks have a label in each of eleven classes ([atlantic.txt](atlantic.txt)).

## The labels stop, the table goes on

Class 11 of the labels is noise of ships and echo sounders, and sperm whales. With it, hardly a day off Hawaii Island and Kauai goes by without a label. The longest runs of the table's hours without any ([runs.txt](runs.txt)):

| Recorder | Universal time | Hours | |
| --- | --- | ---: | --- |
| Hawaii 28 | 4 October 2018, 07 h, to 19 November, 18 h | 1,116 | To the end. "No effort" in the paper's Figures S3.1 and S3.7 |
| Hawaii 20 | 5 July 2015, 22 h, to 18 August, 00 h | 1,035 | To the end. "No effort" |
| Hawaii 18 | 8 September 2014, 11 h, to 12 October, 16 h | 822 | To the end. "No effort" |
| Hawaii 22 | 23 February 2016, 12 h, to 19 March, 00 h | 589 | To the end. "No effort". NOAA's archive: from 26 February unusable, "surfaced prematurely", "recovered by fishing boat" |
| Hawaii 14 | 29 November 2012, 06 h, to 20 December, 16 h | 515 | A gap. The deployment is not in the paper |
| Hawaii 13 | 28 June 2012, 07 h, to 18 July, 02 h | 476 | To the end. Not in the paper |
| Kauai 5 | 6 August 2016, 16 h, to 21 August, 12 h | 357 | A gap. In the paper, not shaded |
| Hawaii 16 | 23 March 2014, 19 h, to 3 April, 15 h | 261 | To the end. NOAA's archive: good data end on the 23rd at 18:00 |

Together 5,171 hours. The next longest run off Hawaii Island and Kauai has 79 rows, with gaps in the recording. The released table has marks in 38 of the 5,171 hours, all from columns that slipped.

**Why there are no labels we do not know:** no usable sound, no search, or labels that were taken out. NOAA's archive rates the sound of 13, 14, 28 and Kauai 5 as good in these weeks. The paper says that the classifier ran on all data. At Manawai labels are sparser, up to 140 hours apart, and we name nothing there.

**What it changes** ([changes.txt](changes.txt)): 7.4% of the rows for Hawaii Island. With both faults mended October has a class in 42% of the hours, not in 33%, and the year 2012 in 50%, not in 29%.

In the [list](silences.csv) "documented" means that the author, the archive or a second table says so, "labels" that no label of any class is there, "candidate" that we have the tables alone. The last three lines are from the [Gulf of Mexico](gulf.md).

## Hours without a recording

[gaps.py](gaps.py) looks for pauses of an hour or longer in the sound of NOAA's archive, by the names of the files and the recorder's own list of blocks ([gaps.csv](gaps.csv)). 338 hours of the table lie in such pauses and have no label: 157 of Hawaii 17 in June and July 2014, 129 of Hawaii 8 in the winter of 2010, 26 of Hawaii 5 in March 2009, and a few of four others. The table has zeros there. In four pauses there are labels in several hours ([mended.txt](mended.txt)), so the author had sound that the archive does not have. We left these as they are. Shorter pauses we did not look for: Hawaii 5 and 8 have many.

## Three recorders with few labels

[shares.txt](shares.txt) has the share of hours with each class for each recorder, from the mended table. Hawaii 25 (May to July 2017) has some class in 3.5% of its hours, the others of the place in 22 to 59%. Manawai 11 and 12 (August 2017 to June 2019) have 5.9 and 8.0%, the others 23 to 39%. It is so for all common classes at once: stenellids are in 2% of the hours of Hawaii 25 and in 15 to 51% elsewhere. One place does not lose all its species at once between two deployments, so we think of the recorder or the search and not of the animals. Table S1.1 of the paper does not have these three, nor Hawaii 2, 3, 13, 14 and 15. For Hawaii 25 the [schedule of 2022](https://doi.org/10.1371/journal.pone.0266424.s001) notes an irregular duty cycle, through a "system malfunction". The author's [dissertation](https://www.cetus.ucsd.edu/docs/dissertations/ZiegenhornPhD2022.pdf#page=148) says that part of the Manawai series was left out "due to low detections, which were presumed to be due to equipment errors". It names no recorder. Manawai 11 and 12 are the two that are missing afterwards.

## Hours that stand twice

From 25 March to 3 April 2014 there are 232, first from Hawaii 16 after its good data had ended, then from Hawaii 17. The mended table calls the first row "no labels" and the second "ok". The numbers of the paper come out with the first.

## The two counts we had planned

[The plan](plan.md) was public before both. It knew the empty weeks and not yet the slip.

**The quiet years.** The paper finds four of eight groups quietest in 2014 and 2018, and says that for two of them this falls together in part with seasons of no effort. Do weeks without labels make these dips? We compared ten cases of a class and a year with 2016. **On the table as it stands three are clearly quieter, where our rule asked for eight** ([years.txt](years.txt)). So by the plan we do not have the paper's pattern and cannot say. Not planned, with the columns mended: four, and seven once four empty stretches are left out as well ([again.txt](again.txt)). The comparison hangs on the stretch in 2016, its reference. Nothing here says that empty weeks make the dips.

**The sound of the empty weeks.** Do short high sounds go on there? **Our control failed, so nothing follows from this count** ([sound.txt](sound.txt), [after.txt](after.txt)).

## Check it without a download

The times of all labels are here: [label-times.csv.gz](label-times.csv.gz) has the start of each of the 284,661 labels in the 328 files, by deployment and class, to the second and in universal time. Class 11 is among them, with 75,973. `python3 proof.py` needs nothing else than this folder and says in a few seconds ([proof.txt](proof.txt)):

- **The eight runs:** for each one the number of labels of any class in it, which is 0, the last label before it and the next one after it. In six runs none comes after
- **The moved counts:** for each of the 24 columns how many hours with a count have no label, as released and moved back. After moving back it is 0 everywhere, and in the seven moved columns every hour of the table with a label has its count. Two columns that we did not move lack one and eight hours

This tells heard from not heard, not how often: where a recorder rested, the table raises the counts. And 4,831 of the labels lie at hours that the table does not have.

[label-files.csv](label-files.csv) has the size and the SHA-256 of the 328 original files. Every one was fetched whole on 29 December 2026 and also had the MD5 that Zenodo gives. `python3 labels.py sums ORIGINALS` compares a folder with the list, `python3 labels.py times LABELS` makes the times again.

## Run it

The table is on [Zenodo](https://zenodo.org/records/7450093) ([SHA-256](../sun-clock/inputs.sha256)), the labels [there too](https://zenodo.org/records/6462487). Python 3.12, NumPy, pandas, h5py, SciPy, and ffmpeg for the sound. Each program prints, the files named above hold what it printed.

```sh
python3 proof.py                         # nothing to fetch
python3 labels.py get LABELS             # makes the folder LABELS with the times of the 328 files, some 200 MB of traffic
python3 columns.py check LABELS TABLES
python3 columns.py mended LABELS TABLES  # writes hawaii-hours.csv.gz
python3 columns.py effect LABELS TABLES
python3 columns.py daily DAILY            # the folder with the author's two daily files
python3 gaps.py
python3 noaa.py
python3 columns.py copy LABELS TABLES COPY
python3 sun.py TABLES COPY
python3 clicks.py LABELS TABLES
python3 labels.py runs LABELS TABLES
python3 hawaii.py TABLES changes
python3 hawaii.py TABLES shares
python3 picture.py
python3 atlantic.py EASTCOAST DAILY
```

`copy` keeps the form of the released files and all their rows, and changes only the seven columns. For the plan: `hawaii.py TABLES`, `years.py bars|made|score|again TABLES`, `sound.py fit|score|after sound TABLES`, `labels.py score LABELS TABLES`.
