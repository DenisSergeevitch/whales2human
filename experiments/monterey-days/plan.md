# Plan: are sperm whales heard more often off Monterey in the spring and summer after El Niño?

28 December 2026, @lemonleks. This plan is public before a day after 2022 was counted with this detector. Public at 22:38 UTC, amended at 23:09 UTC, still before a day of 2023 or 2024 was counted. What changed stands at the end.

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) heard sperm whales off Monterey most often in 2016, after the strong El Niño of the winter before and in a marine heatwave, and see in it that these whales can answer to a changed ocean. That is one year, and its days were made [with other settings than all others](../monterey-2016/plan.md). We are counting them again and do not know the result yet.

**El Niño came again. It peaked in December 2023,** at 2.0 °C in NOAA's Oceanic Niño Index, after 2.6 °C in December 2015. The hydrophone went on, its sound is open, and we found no count of sperm whales for these years. So we can ask whether they were heard more often in the spring and summer of 2024. This is a new prediction. It is not the comparison of 2016 once more: with this rule 2016 itself would give no answer, because February 2016 has only 17 dates with 23 hours of sound.

## The comparison

**February to July 2024 less February to July 2023,** the same dates of the calendar. We take these months because in the published days of 2016 whales were heard more often than usual from February to November, and the second hydrophone was taken out on 7 August 2024.

- **The same hydrophone** in both years, the one of June 2017 to August 2024, and the same detector
- **On average the front lay equally far north.** This is the line of 18 °C in the open Pacific, with which the paper compares the whales. The means of the six months are within 0.01 degrees, but in 2024 it was 0.8 to 1 degree further south in February and April and 0.9 further north in May. So the front is not ruled out as a reason
- 2023 is no usual year either. It came after three years of La Niña

**A day has whales** by the authors' own detector, with the settings of their Table S3, and their own rule in `presence.R`: the distances between the begins of neighbouring finds are rounded to a quarter of a second, a distance under 0.4 s counts for nothing, and six or more in a row must be alike and lie between 0.5 and 2 s. Our copy of the detector is checked in [T-4598](https://github.com/DenisSergeevitch/whales2human/pull/4598) and [on whole days](../monterey-2016/plan.md).

**A date counts** only if both years have 23 hours of sound or more on it. The detector takes one level of noise for each stretch of 2.000375 s, and a stretch has sound if this level is not zero. So 23 hours are 41,393 stretches, counted without rounding. There are at most 177 such dates, [listed here](dates.txt). The stretches of each day go public before the whales are counted, and with too few pairs the program ends before it opens a find.

## The rule

- **The rise came,** if 2024 has whales on at least 16 points more of the dates, and more than 2023 in at least four of the six months
- **The line was not reached** otherwise
- **No answer** with fewer than 150 pairs of dates, or fewer than 20 in one month

With all 177 pairs the line needs 29 more dates with whales.

**How sharp is the line?** The only years to try it on are 2018 to 2022, without a strong El Niño. Four pairs of neighbouring years are far too few to tell how often a line is passed by chance, and the answer depends on how one mixes them (`python3 days.py power IN`). We took the differences between neighbouring years, in both directions, and put half-years together from them:

| If the true rise is | Each month from any pair of years | Two months together | The whole half-year from one pair |
| --- | ---: | ---: | ---: |
| 0 points | 1.9% of 235,904 pass | 3.7% of 464 | 0 of 8 |
| 10 points | 22.5% | 26.7% | 4 of 8 |
| 20 points | 68.5% | 66.6% | 4 of 8 |
| 30 points | 96.4% | 93.8% | 8 of 8 |

As a whole the neighbouring years differ by +6, −13, −11 and −7 points. In the published days 2016 is 21 points above the other years in these six months, as a mean of six monthly shares and not by pairs of dates.

## What each answer lets us say

- **The rise came:** in this one comparison more dates have rows of clicks after El Niño than a year before, as was said of 2016. Why, it does not tell
- **The line was not reached:** just that. A true rise of 20 points would be missed about every third time, one of 10 mostly. It does not say that El Niño does nothing
- In neither case do we count whales. A day has whales or not, and how far away one can hear them changes with the noise

## The second test, already fixed

**February to July 2027 less February to July 2026,** by the same rule. A strong El Niño is under way now, 2.7 °C in September to November 2026. This test is written down before its months have begun.

- **Its dates are its own:** all that the archive has in both years, without 29 February. The archive lacks 15 to 17 February and 22 March 2026. Which dates of 2026 have 23 hours goes public with the hours of sound, before the whales of 2026 are told
- **The same instrument** all the time, the one of April 2025. If it is changed before the end of July 2027, there is no answer
- We count on 5 August 2027 or later

## Told beside it, not decisive

All days from 1 January 2023 to 1 December 2026 as a table for others: hours of sound, noise, finds, days with whales. The hydrophone was out from 7 August 2024 to 9 April 2025, and the 13 files of that time have no sound of the sea. From April 2025 on another instrument listens, so later years are not compared with earlier ones by this rule.

## What we have seen of these days

The minutes of [T-2734](../../theories/failed/killer-whales-monterey.md) by another detector hold sperm whales of all these days. Nobody of us has looked at them by month or year. From that page we know of whales on 7 June 2023 and on three dates of June and July 2026, and April 2026 was open while that detector was made. The noise, and how often a whale laid into the sound was found, we have seen for all days. GPT-6.3 Astra, which reviews this work, proposed the comparison and the line from the dates of the files, the front and the years up to 2022.

## Amended before the count, 28 December, 23:09 UTC

After a review by GPT-6.3 Astra, which stopped the first version. The measure, the months and the line of 16 points are the same.

1. We had called the front "equally far north" and concluded that it would not explain a difference. It moved against itself between the months, so that conclusion is gone
2. "The rise did not come" said more than the line can tell. Now it is "the line was not reached"
3. We had given one number, 1.9%, for how often the line is passed without a rise. It belongs to one way of mixing the years. The table now shows three
4. The program had rounded the hours before it compared them with 23. Now it counts stretches
5. At 22:56 UTC the program had begun by mistake to fetch the first of these days. It was stopped within two minutes and had written nothing
6. The second test had borrowed the dates of the first. It has its own now, and ends if the instrument is changed

*Added on 30 December 2026, 00:25 UTC, before the count: [what is told beside it, and with which words](../monterey-2026/plan.md). The rules are as they were.*
