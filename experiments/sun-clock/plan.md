# Do our click and sighting tables run on the clock we think? Let the sun decide

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before any hour of day was looked at.

## Question

Many pages here join a public table of whale clicks to a second table: wind, ships, lightning, another species. Some tables do not say which clock they use. A hidden shift of 4, 5 or 10 hours is as long as the windows these pages score. It would hide a real reaction or move it before its cause.

Most dolphins click more by night. People see whales only by day. So sunset and sunrise can serve as the true clock. **By how many hours is each table off from the clock our pages assumed, and does a published verdict change when that is put right?**

This is an audit of data. It says nothing new about whales and passes no check of the progress bar. It can settle whether an unknown clock of up to about two hours, or a larger one, stands behind the joined pages.

## Closest results

- [T-2636](../../theories/failed/pacific-pace-hour.md) did the same kind of check for one set of raw recordings: read as universal time, the evening chorus of fish and shrimp comes after sunset at four Pacific places. That is the idea used here for tables.
- [T-2784](https://github.com/DenisSergeevitch/whales2human/pull/2784) fixed the clock of the Alaskan sperm whale table. The clicks drawn by its owners on axes marked "h (UTC)" match it hour by hour. Size labels jump at midnight UTC, and nine hours have a wrong name on days when American clocks go forward. We do not redo that table.
- [T-2101](https://github.com/DenisSergeevitch/whales2human/pull/2101) looked at the drift of a recorder's clock, [T-93](../../LOG.md) to T-101 at the clocks of paired tags, both in seconds. Here the question is hours.
- [T-2774](https://github.com/DenisSergeevitch/whales2human/pull/2774) wrote "The click table names no time zone" and tried its result with clocks 5 hours apart. The number moved by up to 4 points.
- In print: that these dolphins click by night is well known (below). We use it, we do not claim it.

## What the owners say about their clocks

Read on 25 December 2026, before the plan: readme files, data pages and papers.

| Table | Stated | Assumed on our pages | Pages |
| --- | --- | --- | --- |
| Western North Atlantic, 11 recorders, 5 minutes ([Cohen 2023](https://doi.org/10.6076/D1WS32)) | nothing in the readme or in the [two](https://doi.org/10.1371/journal.pone.0264988) [papers](https://doi.org/10.3354/meps14396). The second says only that time was taken from sunset to sunrise | universal | T-2774 (joined to wind), T-2760, T-2769, T-2789 (inside the table) |
| Hawaii, 3 recorders, hourly ([Ziegenhorn 2022](https://doi.org/10.1371/journal.pone.0266424)) | nothing in the readme. [The paper](https://doi.org/10.1002/ece3.9688) draws hours in Hawaiian time | universal | T-2769 (inside the table) |
| Gulf dolphins, 5 minutes ([R6.x805](https://doi.org/10.7266/n7-r2jy-s126)) | universal: every time ends in Z | universal | T-2752 |
| Gulf sperm whales, 5 minutes ([R4.x267](https://data.griidc.org/data/R4.x267.180:0012)) | universal: "GMT", and Z | universal | T-2752, T-2706 (joined to ships), T-2732 and T-2164 of other owners |
| Pacific white-sided dolphins, hourly ([Alksne 2024](https://doi.org/10.5061/dryad.95x69p8rj)) | universal: every time ends in Z. Paper and readme name no zone | universal | T-2790 |
| Alaskan sperm whales, hourly | shown to be universal by T-2784 | universal | T-2672 (joined to killer whale calls) |
| Gulf, 16 recorders of Cornell | nothing, and the table has days only. **The sun cannot judge it** | universal days | T-2732 of another owner |
| 41 ship surveys at [OBIS-SEAMAP](https://seamap.env.duke.edu) | per survey: [stated.csv](stated.csv). 22 say local time. 3 say local time and have a column for the zone. 5 have a local and a universal column and do not say which is public. 1 contradicts itself. 10 say nothing | none, order only | a running study of the distance between groups |
| Whale watching off the Azores: [MONICET](https://doi.org/10.14284/599), [Futurismo](https://doi.org/10.15468/6stn22) | nothing | the same clock in both | T-2777, T-2780 |
| Observers on Chilean longliners (ASIPA) | nothing found | none, order only | T-2801 |

The pages were found with one fixed search over the main branch and the research branches at hand: dataset DOIs, file names and folder names of these tables. Tables of photographs (Happywhale) are not judged: no page joins them by the hour. The statements on the survey pages were read through a search service, because the site answers scripts with an error.

## What was already seen

- Structure and counts, below. Which dates and places hold dolphins.
- **The labels on the days when clocks change.** In spring American clocks skip 2:00 to 3:00. In the Atlantic table that hour is there on all three such Sundays, with recording at 9 to 11 of 11 places. So the labels are not raw American summer time. The hourly Hawaiian labels also run on without a break.
- What the owners print about habits by day and night (below). They could convert their clock, we take only the sign.
- From T-2777: 297 of 325 trips that are in both Azores tables match within 10 minutes and 2 km. So these two share a clock.
- **No hour of day of any click or sighting.**

## Data and counts

[inputs.sha256](inputs.sha256), [results/count.txt](results/count.txt). All are CC0 or CC BY-NC. We publish counts only and no places. [fetch_surveys.py](fetch_surveys.py) fetches the surveys again.

| Table | Series | Dates each | Weeks |
| --- | --- | ---: | ---: |
| Gulf (control) | *Stenella* and Risso's dolphins at 3 deep recorders | 78 to 1,334 | 302 |
| Pacific white-sided dolphin (control) | type A clicks at 4 places. Type B at one place has 34 dates and drops out | 270 to 599 | 414 |
| Western North Atlantic | common dolphins at 11 places | 372 to 1,083 | 157 |
| Hawaii | four kinds at 3 places | 92 to 2,379 | 490 |
| Ship surveys | 41, whales and dolphins only, 13,453 sightings | 10 to 47 | 1,168 dates |
| Azores trips | 8,453 and 4,208 | | |
| Chilean longliners | 1,168 notes of whales and dolphins with a time | | 544 dates |

**Habits used, as printed.** Common dolphins: "highly consistent nocturnal activity patterns across sites and seasons" (Cohen 2023). Hawaii: *Stenella*, bottlenose or melon-headed, rough-toothed dolphins and pilot whales are heard far less by day (Ziegenhorn 2023). Type A clicks more by night (Alksne 2024, [Soldevilla 2010](https://doi.org/10.3354/ab00224)). Gulf: no print used for this table. *Stenella* as in Hawaii, Risso's dolphins by night as [off California](https://doi.org/10.1121/1.3257586).

## Rule for the click tables

1. **Date.** A date as the table labels it, with at least 22 hours recorded and at least 3 pieces with clicks (5-minute pieces, or for hourly tables the sum of the counts). A series is one kind at one recorder with at least 60 such dates.
2. **Middle of the activity.** The pieces of a date are laid on a circle of 24 hours, in quarter hours. Their mean direction is taken from solar midnight at that place and date (day animals: from solar noon). A date counts as one vote, whatever the number of clicks. This uses sunset and sunrise together: solar midnight is the middle between them.
3. **Shift.** The mean over the dates of a series, then the mean over the series with equal weight. Its angle is the shift: how many hours the labels run ahead of universal time.
4. **Range.** 95%, 1,000 draws of whole weeks (all series together) and of series.

| Answer | Condition |
| --- | --- |
| **As assumed** | the whole range lies within 2 hours of 0 |
| **Off by N hours** | the range lies wholly beyond 2 hours, is at most 4 hours wide, and the shift is 3 to 10.5 hours. N is good to about 2 hours |
| **Cannot tell** | otherwise, or if fewer than two thirds of the series lie within 3 hours of the joint value |

A shift near 12 hours means that the habit was taken the wrong way round. It is never read as a clock.

**Summer time.** The same middle, 28 days before and 28 days after American clocks change, all series and years together. The step in spring minus the step in autumn, halved, is 0 for a clock without summer time and 1 hour for one with it. "Summer time": the 95% range leaves out 0 and holds 1. "No summer time": it holds 0 and lies below 1. This needs no knowledge of the habit, because a habit has no reason to jump on that Sunday.

**Controls first.** The Gulf and the white-sided dolphins are marked as universal time. Program `controls` runs on them alone, before the others are opened, and plants shifts of ±1, ±4, ±5 and ±10 hours and summer time. **If either control prints "off by N", the rule is wrong and no table gets a verdict.** If a control prints "cannot tell", this is reported and weakens the rest.

## Rule for the ship surveys

People do not follow the sun but office hours. So two things are asked of each survey with at least 10 dates, once with the labels read as universal and once as legal time of the nearest coast (eastern, central in the Gulf west of 85° W, Atlantic time in the Caribbean, with summer time).

1. **Darkness.** On how many dates is something sighted while the sun is more than 6 degrees below the horizon? A clock is **ruled out** if that is so on at least 3 dates and at least 10% of the dates. This needs no assumption on working hours: nobody sees a whale in the dark.
2. **Middle of the day.** The mean sighting time of each date against solar noon. A clock **fits** if the 95% range (dates drawn again) lies within 2 hours.

The verdict is the one clock that fits and is not ruled out. If both or none do, "cannot tell". The verdict is then laid beside the owner's statement. The longliners are judged alike with Chilean legal time, although their time is that of the fishing line and crews work at night, so "cannot tell" is likely.

## Rule for the Azores

Azores legal time is one hour behind universal time in winter and equal to it in summer. The sun cannot tell these apart. Trips can: they start by legal time. We compare the start times of trips 28 days before and after clocks change (last Sundays of March and October). The shift that lays the two curves on each other (smoothed with 15 minutes), October minus March, halved, is 0 if the labels are legal time and 1 hour if they are universal. Same ranges and conditions as for summer time above. As a comparison the same is done six weeks further into summer, where no clock changes.

## Can the rule see it? Can it be fooled?

[results/trials.txt](results/trials.txt), 200 made-up tables a row, seed 7. The real dates and places are kept. Made-up animals click in bouts, four times as often in "their" half of the day. That half begins and ends at sunset and sunrise, moved by about an hour for each kind and 0.7 hours for each place at random.

| Planted: answer counted | Gulf | White-sided | Atlantic | Hawaii |
| --- | ---: | ---: | ---: | ---: |
| Nothing: "as assumed" | .80 | .76 | .89 | .97 |
| Nothing: wrongly "off" | 0 | .01 | .01 | 0 |
| 1 hour: "as assumed" | .23 | .33 | .45 | .19 |
| 4 hours: "off", right to 2 h | .69 | .61 | .66 | .75 |
| 5 hours: "off", right to 2 h | 1.00 | .94 | .98 | .99 |
| 8 hours: "off", right to 2 h | .99 | .98 | 1.00 | 1.00 |
| 10 hours: "off", right to 2 h | .99 | .93 | .94 | 1.00 |
| Summer time: step found | .71 | .34 | .93 | .84 |
| No summer time: wrongly a step | .02 | .05 | 0 | .03 |
| Weak habit (twice as often), 5 hours: "off" | .94 | .84 | .98 | .98 |
| Habit 2 h off the sun: wrongly "off" | .02 | .04 | .07 | .01 |
| Habit moves 2 h with season: wrongly "off" | 0 | 0 | 0 | 0 |
| A third of the places click by day: wrongly "off" | 0 | .01 | 0 | 0 |
| All click the other way round: wrongly "off" | .06 | .15 | .17 | .03 |

**What this means for the reading.**

- Shifts of 5, 8 and 10 hours are found nearly always. A shift of 4 hours is found less often, and otherwise ends as "cannot tell".
- **A shift of 1 hour cannot be found by the level.** It ends as "as assumed" or "cannot tell". So "as assumed" means "within about 2 hours". Only the summer time step can show one hour.
- **The strongest rival is a habit that is off the sun by itself**, for example animals that are busiest before dawn. If every kind were off by 2 hours on average, the rule would call 7% of right Atlantic tables wrong. All those false calls are small shifts. One kind alone carries the Atlantic table, so the other kinds with a printed habit are reported beside it.
- If a third of the places clicked by day, the answer is "cannot tell" in 83 to 89%, and wrongly "off" in at most 1%.
- Animals that follow the clock and not the sun give the same answers. The level does not need the tie to the sun.
- Ship surveys, 20 made-up crews each, who watch from about 7:30 to 17 h legal time, with 1% of the times mistyped: the right clock is named in 88%, none in 12%, the wrong one in none of 2,460. The same holds if the watch runs two hours later (84%).
- Azores: the right clock is named in 76 to 82%, "cannot tell" otherwise, the wrong one in none of 800. A change of timetable by half an hour with the season was planted in one table of five.

## Which pages will be run again

| If | Then |
| --- | --- |
| the Atlantic table is off by N | T-2774 with the wind moved by N hours: `wind_table.py unpack`, [shift_wind.py](shift_wind.py), `gale.py TABLES WIND score` |
| it is as assumed | the same with the wind moved by −2, −1, +1 and +2 hours, which is what the rule cannot see |
| the Atlantic or the Hawaiian table is off | T-2760, T-2769 and T-2789 compare pieces of one table with the same clock time on other days. A constant shift moves both sides alike and cannot change a number. Said, not run |
| labels have summer time | those three pages again, with the labels put right |
| the two Azores tables differ | T-2777 and T-2780 again |
| a survey's clock differs from its owner's statement | named in the table for later users. No page here uses these hours |

Own merged pages get a dated note if a number changes. For open pages and pages of others, old and new numbers stand in the result table only.

## What it cannot show

- Shifts under 2 hours, drift of a clock, or single wrong recordings, unless they hold for most of a table.
- The clock of a table without hours (Cornell) or without dolphins or people.
- Whether a kind truly clicks by night: we take that from print.

## Commands

NumPy is needed. INPUTS holds the folders named in inputs.sha256.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -I experiments/sun-clock/sunclock.py INPUTS count
python3 -I experiments/sun-clock/sunclock.py INPUTS trials 200 7
python3 -I experiments/sun-clock/sunclock.py INPUTS controls
python3 -I experiments/sun-clock/sunclock.py INPUTS score
```

## Notes after the score (25 December 2026)

- **A mistake in the plan.** T-2769 does not use the Hawaiian table. It only names it as one that it left alone. So no published page had taken that table for universal time. The assumption was ours.
- First version of this plan (`071e5452d`) went out with four places not yet filled in. `0ada1b3a2` filled in the numbers of the trials. No rule changed, and no hour of day had been looked at.
- Each date of a ship survey was drawn again, not each week, because a survey lasts two to eight weeks.
- `after.py`, `starts.py` and `first_files.py` were written after the score.

## Notes after the review (25 December 2026)

The review found that the text above does not suffice to reach the counts. These rules stood only in [sunclock.py](sunclock.py), which was public with the plan and has not changed since.

- **Places used for the sun**, degrees north and west. The Atlantic ones come from the readme of the table, those of the Gulf from the list of recorders in its archive, those of the white-sided dolphins from the table in Alksne 2024. For Hawaii we did not note the source. An error of one degree of longitude moves the result by four minutes, so it would not matter here.

| Table | Places |
| --- | --- |
| Western North Atlantic | HZ 41.06, 66.35 · OC 40.23, 67.98 · NC 39.83, 69.98 · BC 39.19, 72.23 · WC 38.37, 73.37 · NFC 37.16, 74.47 · HAT 35.30, 74.88 · GS 33.67, 76.00 · BP 32.11, 77.09 · BS 30.58, 77.39 · JAX 30.28, 80.22 |
| Hawaii | Hawaii 19.58, 156.02 · Kauai 21.95, 159.89 · Manawai 27.73, 175.64 |
| Gulf | MC 28.85, 88.47 · GC 27.56, 91.17 · DT 25.54, 84.63 |
| White-sided dolphins | OCNMS 47.50, 125.35 · PS 36.30, 122.39 · CINMS_C 34.32, 120.81 · SCB_H 32.84, 119.17 · SCB_T 32.89, 117.56 |

- **Legal time of the ships**, by the place of each sighting. South of 23° N and east of 72° W: universal minus 4 hours all year. South of 31° N and west of 85° W: minus 6 hours. All else: minus 5 hours. The last two gain an hour in American summer time, by the rules of each year.
- **Weight of a date.** Each date gives an arrow on the 24-hour circle. Its pieces are averaged as shares, so the number of clicks does not count, but the arrow keeps its length: a date whose clicks are spread over the day has a short one and counts less. The arrows of a series, and then those of the series, are averaged in the same way. "One vote" can also be read as arrows of equal length. Then the dates give Gulf −0.18, white-sided dolphins −0.71, Atlantic −0.37 and Hawaii −9.80 hours in place of −0.21, −0.79, −0.49 and −9.80. All answers stay, also for summer time ([review.txt](results/review.txt), part 1).
- **Alaska.** The table above says that T-2784 showed the whole table to be universal. It checked one recorder of seven (CB) against drawings. At the other six only the jump of the size labels falls on the same hour.
- [check.py](check.py) is the program of the second agent. [review.py](review.py) holds the checks its review asked for. Both were written after the score.
