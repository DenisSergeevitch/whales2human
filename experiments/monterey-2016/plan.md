# Plan: does 2016 keep the largest share of days with sperm whales off Monterey if all years are counted alike?

28 December 2026, @lemonleks. This plan is public before the sound of 2016 is counted again.

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) listened to 2,640 days of MBARI's hydrophone off Monterey, August 2015 to December 2022. They write that sperm whales "were most often detected in the CCCS during 2016", a year of a marine heatwave and a strong El Niño, and see in it that the whales can answer to a changed ocean. On 63% of the days of 2016 they were heard, on 39 to 50% in the other years.

**All 347 days of 2016, and no others, were made with other settings of the detector.** We ask on how many days of 2016 whales are heard with the settings of the other years.

## What we know before the count

From the authors' own [tables of finds for each day](https://doi.org/10.5281/zenodo.7860426), without any sound:

| | 2016 | August to December 2015, and 2017 to 2022 |
| --- | ---: | ---: |
| Days | 347 of 347 | 2,293 of 2,293 |
| Step from one window to the next | 128 samples (8 ms) | 26 samples (1.6 ms) |
| Shortest and longest find | 1 and 4 steps, 8 and 32 ms | 5 and 20 steps, 8.125 and 32.5 ms |
| Finds on a day, median | 14,899 | 3,072 to 6,969 by year |

- Table S3 of the paper names one detector, that of the other years: windows of 512 samples, 95% overlap. The paper, its supplement and the README do not say that 2016 is different. The head of the authors' `presence.R` still names "1/4/4 frames"
- The change comes on 1 January 2016 and goes after 31 December 2016. The hydrophone was replaced on 13 June 2017, so that is not the reason. The sound files of 2016 have the same form as all others
- **Which way it works we do not know.** The settings of 2016 give more finds. That can make more rows of clicks, but also break them, because a row counts only if nothing lies between its clicks
- The step alone does little: with the times of the other years put on the coarse step, their rule gains five days and loses three (worked out by GPT-6.3 Astra, which reviews this work)
- **On the same hydrophone and the same days of the calendar,** August to December 2015 and January to May 2017 beside 2016, both with 23 recorded hours or more: whales on 160 of 245 days in 2016 and on 117 of 245 in the other two years

## The copy of the detector

The detector is the "band limited energy detector" of Raven Pro. What its settings leave open we read off the authors' tables and nine pieces of 20 minutes: which bins are added up, that the noise is one number for about every two seconds, from which window it is taken, and that Raven seems to work in single precision. [`detector.py`](detector.py) then gave all 16,554 finds with the same start and length. On two whole days on which we tried the program, 10 February 2016 and 18 February 2018, it gave all 6,981 and all 135.

**The proof** is on days on which it has not been tried, each with the settings that the authors used:
- Seven hard days, picked by GPT-6.3 Astra from the tables: 3 and 4 August 2015, 3 May and 20 September 2016, 25 January and 11 March 2017, 13 July 2018. Some have whales by a single row
- 10 days drawn at random from August 2015 to May 2017 without 2016, and 10 from July 2017 to 10 December 2018. Later days are [reserved](../monterey-accuracy-reserved.csv) for other tests
- Every day of 2016 with its own settings, and 120 days of other years with theirs, 60 of each hydrophone

A day agrees if at least 99.9% of the finds are the same in both directions, start and length, and the yes or no is the same. **We go on only if all of the 27 days agree.** Of 2016 at most 1% of the days may differ, and we name each. The lists are drawn: [`days-proof.txt`](days-proof.txt), [`days-2016.txt`](days-2016.txt), [`days-other.txt`](days-other.txt).

## The count

All 347 days of 2016, whole, with the settings of the other years and the authors' own rule (a row of six equal distances, `presence.R`). We leave nothing out, a day that is only partly recorded stays a day, as in the paper.

**1. The place of 2016.** The next largest share is that of 2018, 178 of 357 days, 49.86%. As many would be 173 of 347.
- **177 days or more:** 2016 keeps the largest share
- **170 or fewer:** it does not
- **171 to 176:** too close to call, because three days read wrongly would change the answer

**2. How much of the lead is left where it can be compared best:** on the 245 pairs of days above. As published 2016 leads by 43 days.

The program writes the new finds into files and shows nothing of them until every day is there and the proof holds.

## Told beside it, not decisive

- How many days change from yes to no and from no to yes, and what the lost rows look like
- The authors looked through 12 days of 2016 by eye and ear and heard whales on five. The published yes and no agree with them on all 12. Do those with the settings of the other years?
- The other way round: the settings of 2016 on the 120 days of other years
- January against July, and their Figure 6 for California, with 2016 counted alike. The season does not hang on 2016: without that year January and July lie 32 points apart instead of 28
- Rows on 25 to 28 July 2016 that repeat every half second, noted in [an earlier card](../monterey-accuracy-card.md) as probably a machine

## What could mislead

- **Fewer days with whales need not mean fewer whales.** The settings of 2016 may hear whales that the others miss. We compare years counted alike, not detectors with the truth
- **The two hydrophones are different instruments.** MBARI's own notes put their sensitivity about 8.6 dB apart near 2.7 kHz. A constant factor does not matter to this detector, but the noise of the instrument itself does. The authors' file of noise begins in July 2017, so the first one was never compared. Therefore the pairs on the same hydrophone
- Whether each row is a whale we do not check

## What we have seen of these data

All 2,640 tables were read for their steps, numbers of finds, and yes or no. Three of the nine pieces lie in visits that are reserved for tests of pace and accuracy (24 February 2019, 3 November 2021, 27 February 2022). There we used the times of the finds in the first 20 minutes and looked at no pace. No day of 2016 has been run with the settings of the other years, and no other day with those of 2016.

## What we will not claim

Not that the main result of the paper is wrong: whales were heard more in winter than in summer in the other years too. Not why 2016 was made differently, only the authors can say. A letter with that one question goes into [the log of letters](https://github.com/DenisSergeevitch/whales2human/pull/4536), and the maintainer decides.

## Amended before the count, 28 December, 22:34 UTC

16 of the 472 days had been streamed at this time. We had looked at the proof of nine days with the authors' own settings (212,465 of 212,471 finds the same, every yes and no the same) and at nothing of the other settings.

1. **The program could have told the count while days of the other years were missing.** The plan above says "every day is there", and now the program holds to it: all 472 days, and at most 1% of the 120 days of other years may differ, as for 2016
2. **Which settings differ, said more simply.** The settings of the detector in Table S3 are those of 2016 too. If the spectrogram has windows of 256 samples with an overlap of 50%, and not of 512 with 95%, Table S3 gives exactly the steps of 2016. Before version 1.6.5 [the batch detection of Raven](https://updates.ravensoundsoftware.com/updates/raven_pro_1.6_update/whatsnew_ravenpro.html) took windows of 256 if nobody had set the view. That this happened here is a guess, only the authors can say
3. **The hop of the noise** is 0.496 s in the tables, as the head of `presence.R` says, and not 0.5 s as in Table S3

## Added 28 December, 22:41 UTC: rows by chance

We tried [a viewer](look.py) on a day of the proof, 13 July 2018, which has whales by a single row. The row stands among sounds of dolphins, and we could see no clicks of a sperm whale in it. With the settings of 2016 the same half minute has 61 finds in place of 40, and no row. Where finds are dense, six distances in a row can be alike by chance, and 2016 has three to five times as many finds as other years.

So we ask this too, of the tables alone and before we have looked: **how many days would have whales by chance?** [`chance.py`](chance.py) moves every find of a day by a random time of up to half a second to either side, 20 times, and applies the authors' rule each time. The finds stay as dense as they were, and nothing regular is left. We tell the share of days with a row, year by year, for all days and for those without whales as published. It is not part of the rule above, and we tell it whatever comes out. The days on which whales click are denser, so for them the number is too high.

**A second way, 23:19 UTC,** proposed by GPT-6.3 Astra after it had seen the first result. A shift by half a second can put two finds closer together than the detector allows. So `chance.py` also takes every stretch of 30 seconds, leaves its first and last find where they are, and gives those between new places at random, none closer than the detector allows. [`chance.csv`](chance.csv) has both:

| | 2016 | The other years, each |
| --- | ---: | ---: |
| Whales as published | 63.4% of the days | 38.6 to 49.9% |
| A row is left after the shift, all days | 18.1% | 5.8 to 10.2% |
| A row is left after the mixing, all days | 20.0% | 6.2 to 9.9% |
| The same on days without whales as published | 3.4% and 7.6% | 0.6 to 2.0% and 1.8 to 3.4% |

None of these is a rate of errors. They say that rows by chance are more frequent in 2016, and that most days with whales are not made by chance.

## Added 28 December, 23:19 UTC: rows that a machine has made

A machine that ticks passes the rule better than any whale, and mixing the finds does not show it. GPT-6.3 Astra found three such days in the tables: finds that keep the beat of one second, of 0.8 seconds and of two seconds for minutes, also across pauses. [`clocks.py`](clocks.py) looks for them on every day, from the tables alone. A whale's pace wanders by some percent from click to click, so its beat is lost after some clicks. A clock keeps it.

We tell for each year on how many days **all** rows keep the beat of a clock, and the shares without these days, as published and with 2016 counted alike. This is not part of the rule above. The search was tried on the days named here, on 26 July 2016, 10 January and 13 July 2018, and on clocks and whales that we laid into days without rows (`python3 clocks.py try`). When this was written it had not been run over all days.

**What came out, 23:45 UTC.** The first version held every row against one common phase and called no day a clock's day. On the nine days named above we saw that this was wrong and mended it: a row is held against the beat by its own phase, and a window may have up to five clocks. Then, of 2,640 days, a clock ticks on 406 for some minutes, and **on three days all rows keep its beat**, one each in 2015, 2016 and 2018 ([`clocks.csv`](clocks.csv)). Without these three days no year changes by more than 0.7 points. A clock on a ship that passes close by can be missed. So here is the hard check too: without every day on which any clock ticks, 2016 still has the largest share as published, 165 of 347 days against 151 of 357 in 2018.

## Added 29 December, 05:42 UTC, before the count: what we tell of the days that change, and what the answers mean

350 of the 472 days were scanned at this time. Of the new finds nobody had seen anything, not even their number.

**What the three answers mean:**
- **177 or more:** 2016 keeps the largest share of recorded days with whales. This does not prove that El Niño was the reason
- **170 or fewer:** it does not. This does not prove that the days lost had no whales
- **171 to 176:** within the three days that we may have read wrongly, so we cannot say

**Every day that changes is named,** from yes to no and from no to yes. Under the settings that gave the yes we tell for each group: how many separate rows of equal distances a day has and on how many days it is only one, how long the longest row is, on how many days all rows have half a second from find to find, and on how many all keep the beat of a clock. Beside them the same for the days that stay yes. In the published tables only 19 of the 220 days have a single row, and 36 have at most two. So if 2016 falls to 170 or fewer, some of the days lost had three rows or more.

**Clocks.** The search of `clocks.py` runs on the new finds of 2016 too. A yes is set to no if all rows of the day keep the beat of a clock, and in the hard check if any clock ticks on that day. All days stay in the count of days, as above.

**The authors' ears.** The 12 days on which they looked and listened helped them to set their rule of six distances (`daily_performance.R`). So they are no independent proof for either setting. We name each day that differs.

**25 to 28 July 2016** each by itself.

[`after.py`](after.py) writes this day by day once the count is told: `days.csv` with the proof of all 472 days, and `rows-2016.csv`. [`rows.py`](rows.py) works out every number of the page from these tables and stops if they do not fit each other. [`pairs.csv`](pairs.csv) names the 245 pairs of days. The programs were tried on invented finds only.
