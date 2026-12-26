# Plan: do sperm whales off Svalbard keep the day, and is that weaker when the sun stays down?

Written before the whale column of the table was used. Owner: @GusevV1987, with Claude Code (Claude Opus 5.6). PR number to be filled in.

**This plan was fixed privately, in a local commit, and not in public. That is weaker than a public plan.** The commit ID and its time are on the result page.

## Question

At about 79° N the sun rises and sets for only four months a year. From late October to late February it stays down.

1. While day and night alternate, are sperm whales heard more in the half of the day around noon than in the half around midnight, comparing hours of the same date?
2. Is that difference smaller in the polar night?

**Who gains.** Hours of clicks are read as hours of hunting, and recorders that sleep part of the day are planned with them. A yes to both says light matters. A yes to the first alone, or a no, says that the pattern read from the published figures should not be used. Every answer comes with its range.

This is about when whales are heard at one place. It says nothing about who called or what another whale did.

## Data

- **Test.** Viivi Pöyhönen, Karolin Thomisch, Kit M. Kovacs, Christian Lydersen and Heidi Ahonen, *Sperm whale acoustic presence and environmental data at recording sites around Svalbard, Norway, 2012-2021*, Norwegian Polar Institute 2023, [doi:10.21334/npolar.2023.1cc4e28b](https://doi.org/10.21334/npolar.2023.1cc4e28b). `presence.xlsx`, 5,598,682 bytes, SHA-256 `b35de706a4ab89019afe37ff5c33139ce856267e5fbae0b97d6b21575196da4f`. 193,470 recorder hours at eight sites. The page's metadata says CC0. A line in its script says CC BY 4.0. We credit it as if it were CC BY. Paper: [Pöyhönen et al. 2024](https://doi.org/10.1038/s41598-024-56287-9).
- One row is one hour of one recorder. At Eastern Fram Strait only the first ten minutes of the hour were recorded. A program searched for clicks and the authors removed its false alarms by hand. A missed whale stays missed, so "not heard" can also mean noise.
- **Practice.** The hourly Alaska counts of [Posdaljian et al. 2024](https://doi.org/10.5061/dryad.4tmpg4fg2) in `experiments/killer-whale-visits/hourly` (S2672G). They serve only to make made-up tables and to learn how often the rule errs.

**Nobody here has scored this table.** On 25 December 2026 its DOI, the polar institute, the site names, "polar night" and "midnight sun" gave no hit in LOG.md, SOURCES.md, the texts of 2,792 pull requests or issue #1062. [#2107](https://github.com/DenisSergeevitch/whales2human/pull/2107) used five example sounds of the paper (S2107A) for click bandwidth.

## What we had already seen

- **The text of the paper.** Whales in 2,125 of 17,150 hours at Eastern Fram Strait, 471 of 20,649 at Isfjorden, 142 of 32,351 at Atwain, almost none elsewhere. None from February to April. At Eastern Fram Strait "most detections occurred during daylight" in the season of day and night; at Atwain in twilight. In the polar night at Atwain most came between 18:00 and 24:00. All of Isfjorden fell in the polar night. These were compared by eye, as counts, and "more data would be needed to confirm these suggested patterns".
- We did not open its figures of hours (6 and 7) or its appendix. The text gives no hours for the polar night at Eastern Fram Strait.
- The other columns of the table: which hours were recorded.
- Three values of the whale column, all 0, printed while checking the file format. No count was made.

So the direction of question 1 was known. It is a fair recount of known recordings. Question 2 was not answered anywhere we looked. A 2025 paper on clicks southwest of Svalbard ([Szesciorka et al.](https://doi.org/10.1121/10.0039060), other recordings) could be read only as an abstract, which names no daily pattern.

**Known elsewhere.** Mostly by day in the Antarctic ([Miller and Miller 2018](https://doi.org/10.1038/s41598-018-23752-1)). In the Ross Sea 2.1 times more by day at one place and no clear difference at another ([Giorli and Pinkerton 2023](https://doi.org/10.3389/frsen.2023.940627)). We know both from their abstracts and one reader's notes, and found no test there of a season without sunrise.

**The paper's "night" is empty.** It calls an hour night when the sun is lower than −24°. In the season of day and night the sun never gets that low at Eastern Fram Strait (−22.1° at the lowest recorded hour) or Atwain (−17.2°). "A low number of detections occurred during the night" therefore says nothing about whales, if −24° is no misprint. This is geometry and needs no score.

**Note, 25 December 2026, before the score.** The title and author order of the table were wrong in the first version of this plan and are corrected above. The sentence on the two Antarctic papers now says how we know them. No rule changed.

## Rules

**Site that decides:** Eastern Fram Strait. Its table has two recorder-years: 23 July 2016 to 18 July 2017 (79.0002° N, 5.6687° E) and 8 September 2018 to 1 August 2019 (79.1665° N, 6.3327° E; the paper says from 20 August 2018, the table starts later).

**Hour.** `dttime` × 24, rounded, is the hour since 30 December 1899. Whales are heard if `sperm_whale` is above 0. A blank or NA is an hour not recorded. An hour listed twice counts once if the rows agree and is dropped if they do not.

**Clock.** We take `dttime` as universal time. The table and the paper name no time zone. Solar time = UTC + 5 minutes + longitude/15 hours + equation of time (NOAA solar calculator). The solar day runs from one solar midnight to the next.

**Halves.** Noon half: solar time from 6 to before 18. Midnight half: the rest. The nearest hour is 13 minutes from a border, so a slightly different sun formula changes nothing.

**Seasons,** by the height of the sun's centre without refraction, from latitude and the sun's declination at solar noon of that day. Polar night: 90° − |latitude − declination| is 0 or less. Midnight sun: |latitude + declination| − 90° is 0 or more. Day and night: all other days. For the deciding site:

| Solar days, first and last | Day and night | Polar night |
| --- | --- | --- |
| First recorder-year | 24 Aug to 21 Oct 2016 (59), 20 Feb to 18 Apr 2017 (58) | 22 Oct 2016 to 19 Feb 2017 (121) |
| Second recorder-year | 8 Sep to 21 Oct 2018 (44), 21 Feb to 18 Apr 2019 (57) | 22 Oct 2018 to 20 Feb 2019 (122) |

The spring days stay in, but should carry no weight, as the paper heard no whales then. That leaves about 103 autumn days.

**Score.** For every solar day a 2 × 2 table: *a* heard and *b* not heard in the noon half, *c* heard and *d* not heard in the midnight half, *n* all. The odds ratio is Σ(*ad*/*n*) / Σ(*bc*/*n*) (Mantel and Haenszel). A day with whales in every hour, in none, or recorded in one half only has no weight. So only hours of the same date are compared, and weeks with many whales cannot make a daily pattern.

**Range.** Hours next to each other are not independent. Days are joined into blocks of four, counted from the first day of each unbroken run of a season in a recorder-year. Blocks with no weight are left out. With *A* and *B* the two sums of a block, *K* blocks and *u* = *A*/Σ*A* − *B*/Σ*B*, the standard error of the log odds ratio is √(Σ*u*² · *K*/(*K*−1)). The 95% range uses Student's t with (Σ*w*)²/Σ*w*² − 1 degrees of freedom, *w* = *A* + *B*.

**Abstain** if fewer than eight blocks have weight, or if one of the two sums is zero.

**Season ratio.** Odds ratio in the season of day and night divided by that in the polar night. The squared standard errors of the logs add up. Degrees of freedom: the smaller of the two.

## Steps the second scorer found open

**Note, 25 December 2026, before the score.** A second agent wrote a program from this plan without seeing `score.py`. On four made-up tables both gave the same numbers to four decimals. It found one wrong number (21 minutes to a border, now 13) and these gaps, which `score.py` had already filled as follows. No rule changed.

- The five minutes belong to solar time only. The paper's sun classes use the start of the hour.
- Blanks are left out before double hours are compared. "Agree" means both heard or both not heard.
- A recorder-year keeps its own position. Days are counted by the calendar, so a day without recordings would not shift the blocks. Part days at the ends stay in.
- If test 1 abstains, nothing is claimed. If only the polar night abstains, test 2 "stays open".
- Season borders are finer than the halves: on 18 April the lowest sun is only 0.015° from the limit. The dates in the table above are binding.
- Sun up against sun down uses the same day tables and blocks. The split of the polar night uses the noon height of each day.
- Other sites: positions of each recorder-year are in `score.py`, from Table 1 of the paper. The five minutes apply there too.
- Strength of a cycle of *P* hours: with *t* the clock of each heard hour (solar time for 24 and 12 h, universal time for 24.84 and 12.42 h), 2·|Σ exp(2π*i* *t*/*P*)| divided by the heard hours. For chance, the sum of each block is turned by its own random angle. Best seven hours: the largest share of heard hours in seven solar clock hours in a row, over all 24 starts. For chance, each block is turned by 0 to 23 whole hours. p = (1 + turns at least as strong)/(1 + 9,999).

The file is named `sperm_whale_vocal_presence_all_locations.xlsx` in the archive. We call it `presence.xlsx`.

## What decides

Two tests, one after the other. The second is read only if the first says yes, so together they keep the 5% limit.

| Result at Eastern Fram Strait | We say |
| --- | --- |
| Test 1, whole range above 1 | **Held.** Heard more around noon while day and night alternate |
| Test 1, whole range below 1 | **Reversed** |
| Test 1, range includes 1 | **Not confirmed.** Twofold odds are excluded if the upper end is below 2 |
| Test 1 held and test 2, whole range above 1 | The difference is **smaller in the polar night** |
| Test 1 held, test 2 range includes 1 or lies below | Whether it is smaller **stays open** |

**The prediction,** from the published pattern: test 1 above 1, test 2 above 1. It fails if either range includes 1 or lies below it.

"Yes in autumn, not seen in the polar night" never counts as "gone in the polar night". Only test 2 speaks about the difference.

**Smallest effect that matters:** twofold odds, for example whales in 40% of the noon hours and 25% of the midnight hours. Someone who records by day only would then count much too many. Weaker patterns may exist, but two recorder-years cannot rule them out.

**Can it be seen?** Real Alaska visits were cut out at a random hour and laid on the recorded hours of this site, August to January, with whales in 10 to 55% of the hours. Two runs of 600 tables each:

| Planted odds, autumn and polar night | Test 1 says yes | Season ratio away from 1 | Both tests say yes |
| --- | ---: | ---: | ---: |
| 1 and 1 | 3.0% (reversed: 3.1%) | 5.0% | 1% |
| 2.5 and 1 | 99% | 95% | 95% |
| 2.5 and 2.5 | 99% | 5.3% | 2% |
| 1.8 and 1 | 86% | 67% | 65% |
| 1.8 and 1.8 | 89% | 5.5% | 3% |

With nothing planted, twofold odds are excluded in 84% of tables. The range for the polar night alone is a little too narrow: it misses 1 in 9% of tables instead of 5%. It is printed but decides nothing.

## Printed, decides nothing

- Test 1 and 2 again: blocks of 1 and 7 days; table clock 1 and 2 hours ahead of UTC; sunrise at −0.833°; each recorder-year alone; test 1 without each block in turn.
- Polar night split by the sun at noon: above −6°, −6° to −12°, −12° and below. Noon twilight lasts through most of it, so the polar night here is not fully dark.
- Hours heard out of hours recorded in the paper's classes (sun above 0°, 0° to −24°, below −24°, at the start of the hour), and sun up against sun down within a date.
- Any daily cycle, whatever its hour: strength of one and of two cycles a day in solar time, and the best seven hours in a row. Chance: the clock of each block gets its own random turn, 9,999 times. The same for 24.84 h (moon day) and 12.42 h (tide).
- The midnight sun season, Atwain and Isfjorden with the same rules. Atwain's evening hours in the polar night were chosen from these very recordings, so this is a recount.

## Strongest other explanations

- **Something else changes with the season:** prey, ice, wind, ships, or which whales are there. Test 2 compares two seasons, so it cannot prove that light is the cause.
- **Noise with a daily clock** would hide whales at fixed hours. The table holds no noise. Such noise should not care about the sun, so it predicts test 2 near 1.
- **A daily tide** that keeps nearly the same solar hour for weeks (K1) could shake the mooring. It drifts by two hours a month, and both autumns have the same phase. We cannot exclude it.
- One place, two recorder-years, and visits of days to weeks by perhaps the same few whales. Nothing here speaks for all sperm whales.

## Order of work

1. This plan, `score.py` and `made_up.py` are committed. 2. A second scorer writes a program from this plan alone and tries it on made-up tables. 3. Both programs score the real table once. 4. The result is written down whichever way it goes. A change after the score is named as such, with both numbers.

```sh
python3 -I made_up.py hours.csv ../killer-whale-visits/hourly rates 101 600     # and seed 102: the table above
python3 -I made_up.py hours.csv ../killer-whale-visits/hourly table "none"      # writes made-up.xlsx
python3 -I score.py made-up.xlsx
python3 -I score.py presence.xlsx > result.json
```

`hours.csv` is the table without its last column (`location,year,month,dttime`). Python 3, NumPy, SciPy.

## Corrections after the score

**Added on 25 December 2026, after the score and after a review. Everything above stands as it was at the score (`f1cfa9097`), and its rules decide.**

- **Recording.** "At Eastern Fram Strait only the first ten minutes of the hour were recorded" is wrong. Both recorders were set to run without pause. The authors analysed the first ten minutes of each hour. "A blank or NA is an hour not recorded" should read: an hour the table does not cover. A row that is missing does not prove that no sound exists.
- **First day of the second recorder.** The archive of the sound calls it good from 9 September 2018, 14:54 UTC. The table starts 24 hours earlier, and the test uses those hours.
- **"The paper's night is empty."** True for the printed limit of −24°, but the paper's figure 6 shows about 11% night, so it was probably drawn with another limit.
- **Tide.** "Both autumns have the same phase" was not measured. A tide that keeps the same solar hour stays an open possibility.
- **Visits.** The number of visits in the output uses a rule that stands only in `score.py`: more than 24 hours without a heard hour ends one.
- **Error rate.** 3.0% "yes" and 3.1% "reversed" with nothing planted make 6.1% wrong calls in the two directions together, not 5%.
- **Name.** We knew the paper's reading before we wrote this plan. By the project's rules the result is exploratory, though planned before our score.
