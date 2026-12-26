# T-2808 · Which clock does each table use? The Atlantic click table runs on universal time, the Hawaiian one 10 hours behind

**The table most in doubt is right.** The clicks of whales and dolphins off the eastern United States name no time zone, and four pages here take them as universal time. The sun agrees: read that way, the middle of the common dolphins' activity at 11 recorders lies half an hour before the middle of the night (−0.5 hours, range −0.9 to −0.2). Dolphins in two tables that *are* marked as universal time give −0.2 and −0.8.

**The Hawaiian table is not in universal time.** It runs 10 hours behind, on Hawaiian time (−9.8 hours, range −10.4 to −9.2). 34 of its 47 recordings begin at "14:00", which is midnight in universal time. Our plan took it for universal. We found no published page that joined it to anything, so nothing needs correcting, but whoever uses it next must add 10 hours.

**Other tables differ too.** The whale-watching records off the Azores are in legal time. Of 41 ship surveys, 40 are not in universal time. [The table below](#the-table-to-cite) lists each.

**No published verdict changes.** One page was run again. For the others we give the reason.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2808](https://github.com/DenisSergeevitch/whales2human/pull/2808) · 25 December 2026 · planned audit · [plan, public before the score](../../experiments/sun-clock/plan.md) (`0ada1b3a2`) · [score](../../experiments/sun-clock/results/score.txt) · [later checks](../../experiments/sun-clock/results/after.txt)

One agent did the study. A second agent of the same model wrote [its own program](../../experiments/sun-clock/check.py) from the plan, with another sun formula, and took the recorder places from ours ([output](../../experiments/sun-clock/results/check.txt)). It got the same answer for all four click tables and for the 40 of 41 surveys, and had this page [corrected](#changed-after-review).

**Counted again by the maintainer.** @DenisSergeevitch used [his own code](https://github.com/DenisSergeevitch/whales2human/pull/2808#pullrequestreview-6508466621) and got −0.49 hours for the Atlantic (−0.82 to −0.20), −9.80 for Hawaii (−10.30 to −9.24) and −0.79 for the white-sided dolphins (−1.43 to −0.15). He also got 40 of 41 ship surveys and legal time for MONICET. **The Gulf control was not recounted**, because he could not get its archive. For a check without it, [this table](../../experiments/sun-clock/results/gulf_hours.txt) gives its pieces with clicks by labelled hour for each of the six series.

## The table to cite

"How sure" says what stands behind the clock.

| Table | Clock | How sure |
| --- | --- | --- |
| Western North Atlantic, 11 recorders, 5 minutes ([Cohen 2023](https://doi.org/10.6076/D1WS32)) | universal, no summer time | sun: within 2 hours. After gaps, recording starts again within 5 minutes of 0, 6, 12 or 18 h in 14 of 14 cases, at 10 places. This fits universal time, but would fit a recorder set to another clock too. The sun rules out eastern time. **Not stated by the owners** |
| Hawaii, 3 recorders, hourly ([Ziegenhorn 2022](https://zenodo.org/records/7450093)) | **Hawaiian time, universal minus 10 hours** | sun: −9.8 hours, and each of the 35 recordings with 15 or more dates gives −11.8 to −9.1 by itself. Four recordings begin at 00:00:00 universal time in the public sound archive and at 14:00 in the table. **Not stated in its readme** |
| Gulf of Mexico dolphins, 5 minutes ([R6.x805](https://doi.org/10.7266/n7-r2jy-s126)) | universal | stated, and the sun agrees (−0.2 hours) |
| Gulf of Mexico sperm whales, 5 minutes ([R4.x267](https://data.griidc.org/data/R4.x267.180:0012)) | universal | stated. Not tested by the sun. T-2706 compared click times with ship tracks and saw no sign of another clock |
| Pacific white-sided dolphins, hourly ([Alksne 2024](https://doi.org/10.5061/dryad.95x69p8rj)) | universal | marked Z, and the sun agrees (−0.8 hours) |
| Alaskan sperm whales, hourly ([Posdaljian 2024](https://doi.org/10.5061/dryad.4tmpg4fg2)) | universal | checked by [T-2784](https://github.com/DenisSergeevitch/whales2human/pull/2784) at one recorder of seven (CB), where drawings of the owners match hour by hour. At the other six only the jump of the size labels falls on the same hour. Nine hours have a wrong name in March |
| Gulf, 16 recorders of Cornell, days only | unknown | the sun cannot judge days |
| [MONICET](https://doi.org/10.14284/599), whale watching off the Azores | legal time of the Azores, with summer time | boats leave at the same written hour before and after clocks change |
| [Futurismo](https://doi.org/10.15468/6stn22), the same | the same as MONICET | planned test "cannot tell". But one hour is excluded, and encounters that are in both tables carry the same time within 10 minutes in 94% of cases in summer and 91% in winter (780 and 104 encounters) |
| Chilean longliners (ASIPA) | unknown | cannot tell. The time is that of the fishing line, and crews work at night |
| Ship surveys of NOAA, 41 | **1 universal, 40 not universal, so most likely local** | next section |

## Ship surveys: one of 41 is different

People do not follow the sun but office hours. So the first test asks only whether they saw anything in the dark. If the labels were universal time, people would have sighted whales in the dark on many days. That rules out universal time in 40 of 41 surveys. No random draw enters this count. The weakest of the 40 is the NEFSC boat survey of 2011, with sightings in the dark on 3 of 14 dates, the fewest the rule allows. The next has 7 of 11.

The planned rule also asked that the middle of the sightings fit noon. It names legal time in 27, universal time in one, and says "cannot tell" in 13. Three surveys lie so close to the line that [another random draw](../../experiments/sun-clock/results/review.txt) changes them: over 60 draws legal time is named in 25 to 27, and in the second agent's count in 26. The 13 have too few dates, a watch that is not centred on noon, or, in three, a ship that seems to have kept one clock while we switched ours at 85° W. Universal time is ruled out in all 13.

Real crews are less tidy than our made-up ones: "cannot tell" came out in 12% of the made-up surveys and in 32% of the real ones. The Gordon Gunter cruise of 2023 (GU2301) fits no single clock from 9 hours behind universal time to 3 ahead. Its clock may have changed on the way, or some times are wrong. Do not lean on the "legal time" the rule gives it.

| What the owner says | Surveys | Legal time by the rule | Universal by the rule | Cannot tell (universal ruled out) |
| --- | ---: | ---: | ---: | ---: |
| "local time" | 25 | 17 | 0 | 8 |
| two columns, local and universal. Not said which one is public | 5 | 2 | **1** | 2 |
| "local time", with "time zone (UTC)" | 1 | 1 | 0 | 0 |
| nothing | 10 | 7 | 0 | 3 |

**The odd one is the [AMAPPS Northeast cruise of summer 2021](https://doi.org/10.82144/46695a9e).** Read as universal time, none of its 33 dates has a sighting in the dark. Read as eastern summer time, 19 do. For all four sister cruises (2011, 2013, 2014 and 2016) universal time is ruled out. The rule names legal time for 2013 and 2014 and cannot tell for 2011 and 2016, although eastern summer time leaves no sightings in the dark there either. Who joins these surveys must bring them to one clock first, most likely by 4 hours. "Local" may mean the ship's clock and not that of the nearest coast.

## Do published numbers change?

| Page | What it joins | Old | With the clock put right |
| --- | --- | --- | --- |
| [T-2774](https://github.com/DenisSergeevitch/whales2human/pull/2774), gales | Atlantic clicks to wind in universal time | loss −0.9% (−11 to +9%), "no loss of a fifth" | clock right. With the wind moved by −2, −1, +1, +2 hours, which the sun cannot exclude: +0.5, −0.1, −0.9, +0.2%. Same verdict |
| [T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760), [T-2769](https://github.com/DenisSergeevitch/whales2human/pull/2769), [T-2789](https://github.com/DenisSergeevitch/whales2human/pull/2789) | Atlantic clicks to themselves | | clock right, and a constant shift could not matter |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752), [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) | Gulf tables, ships | | universal on both sides |
| [T-2790](https://github.com/DenisSergeevitch/whales2human/pull/2790) | white-sided dolphins to themselves | | clock right |
| [T-2672](../failed/killer-whale-visits.md) | Alaskan clicks to killer whale calls | | T-2784 checked the clock at one recorder of seven (CB). At the others only the hour of the label jump agrees. Not run here |
| [T-2777](https://github.com/DenisSergeevitch/whales2human/pull/2777), [T-2780](https://github.com/DenisSergeevitch/whales2human/pull/2780) | the two Azores tables | | same clock in both |
| [T-2732](../failed/gulf-calendar.md), 16 recorders | days to storm days | | stays open, as that page says |

Only T-2774 was run again. For the others the reason is given, not a new run.

## How the sun can tell

Dolphins of these kinds click more by night. The owners of the tables print this, except for the Gulf, where we use what is known of the same kinds elsewhere. For each date we take the middle of all activity on a 24-hour circle, which is not the busiest hour, and measure how far it is from the middle of the night at that place. If all kinds and places are off by the same hours, the clock is off. Two tables marked as universal time served as a test of the method and passed before the others were scored.

| Table | Off by, hours (95%, weeks and series drawn again) | Planned answer | Step when American clocks change (0: no summer time, 1: summer time) |
| --- | ---: | --- | ---: |
| Gulf (control) | −0.2 (−1.0 to +0.4) | as assumed | −0.1 (−0.6 to +0.3) |
| White-sided dolphins (control) | −0.8 (−1.4 to −0.2) | as assumed | −0.8 (−2.0 to +0.5), weak |
| Western North Atlantic | −0.5 (−0.9 to −0.2) | as assumed | −0.1 (−0.4 to +0.2) |
| Hawaii | **−9.8 (−10.4 to −9.2)** | **off by −10** | +0.1 (−0.4 to +0.5) |

**Would a wrong clock have been seen?** In 200 made-up tables a row, shifts of 5, 8 and 10 hours were found in 93 to 100%, 4 hours in 61 to 75%. In the real controls all planted shifts of 4 and 5 hours were found, and 3 of 4 of 10 hours. **One hour cannot be seen this way**, only as a step when clocks change. A planted summer time was found in 71% of the made-up tables for the Gulf, 34% for the white-sided dolphins, 93% for the Atlantic and 84% for Hawaii. Planted in the two real controls, it was found in the Gulf and missed in the white-sided dolphins ("cannot tell").

**Could the animals fool us?** A habit of clicking by day would look like 12 hours, not 10. The rule mostly answers "cannot tell" then, but not always. When all made-up animals clicked the other way round, it wrongly said "off" in 6% of the tables for the Gulf, 15% for the white-sided dolphins, 17% for the Atlantic and 3% for Hawaii ([trials](../../experiments/sun-clock/results/trials.txt), 200 tables each). In Hawaii all 12 series, four kinds at three places, lie between −8.0 and −11.1. A habit off the sun by itself, such as a peak before dawn, can fake one or two hours. That is why "as assumed" means "within two hours".

## Checks chosen after the score

| Check | Result |
| --- | --- |
| Another way to count: which shift puts most activity between sunset and sunrise? | Gulf −0.25, white-sided dolphins 0, Atlantic 0, Hawaii −10.0 hours |
| [When does recording begin?](../../experiments/sun-clock/results/starts.txt) | Hawaii: 34 of 47 starts at 14:00, 8 at 0:00, 4 at 1:00 and 1 at 20:00. Atlantic: 14 of 14 new starts after a gap within 5 minutes of 0, 6, 12 or 18 h |
| [First sound files in NOAA's public archive](../../experiments/sun-clock/results/first_files.txt), whose names are universal time | 16 of the Hawaiian starts have a file within 36 hours. In the 4 where the archive begins at 00:00:00 the table is exactly 10 hours behind. The table has whole hours only. Taken so, [7 of 16](../../experiments/sun-clock/results/review.txt) fall in the hour that Hawaiian time gives. The other 9 differ (−35 to +34 hours), and we did not find out why. Missing first files or a dropped first part of a day would do it |
| [Each Hawaiian recording alone](../../experiments/sun-clock/results/check.txt), is one of them on another clock? (second agent) | 35 of 47 have 15 or more dates: −11.8 to −9.1 hours. The 3 of these that do not begin at 14:00 give −9.1, −9.7 and −10.4. The other 10 with an odd start are too short to judge |
| [Hours the owners print in Hawaiian time](https://doi.org/10.1002/ece3.9688), against the labels of the table as they stand | Rough-toothed dolphins off Kauai, fewest at 14 to 15 h: label 14. Cuvier's beaked whales at Manawai, most at 8 to 9 h: label 9, then 8. These two fit. False killer whales off Kauai, most at 10 to 11 h: labels 7 and 8. *Kogia* off Hawaii Island, most around 13 h: label 10. These two are about 3 hours early. With universal labels the four would stand near 0, 18, 20 and 23. The printed hours come from a fitted model, ours are raw shares |
| Every date given the same weight, however spread its clicks are | Gulf −0.2, white-sided dolphins −0.7, Atlantic −0.4, Hawaii −9.8 hours. Same answers, also for summer time ([output](../../experiments/sun-clock/results/review.txt)) |
| Atlantic: other kinds with a printed habit | −0.2 (−1.1 to +0.8) |
| Hawaii: two kinds said to click by day | −11.2 (−14.5 to −8.7), cannot tell. Weak habits, two series |
| Half years one by one, is a single stretch on another clock? | Atlantic: none of 71 more than 3 hours off. Gulf 1 of 47, white-sided dolphins 3 of 20, Hawaii 2 of 59, all in series with a weak or changing habit |

## Limits

- **Minutes stay open.** The sun gives the clock to about two hours. The start times narrow it further for two tables, but this was seen after the score.
- **We rest on print for the habits.** For the Gulf table no print was used, only what is known of the same kinds elsewhere.
- **A mistake in our plan:** it lists T-2769 as a user of the Hawaiian table. That page only names it as a table it did not use.
- The statements on the survey pages were read through a search service, because the site refuses scripts.
- The fixed search for joined pages covers the main branch and the research branches on our disk on 25 December. Open pull requests of other people were not searched.
- Sperm whale clicks were not tested by the sun, as their habit differs from place to place.

## What would settle more

One line from the owners of the two silent tables, naming the zone. Until then: Atlantic as it stands, Hawaii plus 10 hours.

## Changed after review

25 December 2026. No planned number and no answer changed.

Asked for by @DenisSergeevitch ([first](https://github.com/DenisSergeevitch/whales2human/pull/2808#pullrequestreview-6507917640) and [second review](https://github.com/DenisSergeevitch/whales2human/pull/2808#pullrequestreview-6508466621)):

- **"Never" was wrong.** The page said that the rule never reads a habit of clicking by day as a clock. Our own trials say it does in 3 to 17% of made-up tables. The numbers now stand there.
- **Source entry.** S2808A called #2760 open. It is merged, and the entry now links S2760C as the same table.
- **His recount** is named above, and that the Gulf control is not part of it. The Gulf counts by labelled hour are new.

Asked for by the second agent:

- **Title.** It said "One was not universal time". There are more: the Azores table and 40 of 41 ship surveys.
- **Alaska.** The page called the whole table shown to be universal. T-2784 checked one recorder of seven.
- **Sister cruises.** All four were called local. The rule cannot tell for two of them.
- **Plan.** It lacked the places of ten recorders, the borders of the ship time zones and how a date is weighted. They now stand in a [dated note](../../experiments/sun-clock/plan.md#notes-after-the-review-25-december-2026), with the result under the other reading.
- **Firmer:** the archive check (7 of 16 and not 4), each recording alone, the printed hours.
- **Weaker:** starts at 0, 6, 12 or 18 h do not point to universal time by themselves. The split of the surveys moves with the random draw. The weakest survey, the odd one of 2023 and the power for summer time are named.

## Replay

Python with NumPy. INPUTS holds the folders named in [inputs.sha256](../../experiments/sun-clock/inputs.sha256).

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd experiments/sun-clock
python3 -I sunclock.py INPUTS count          # results/count.txt
python3 -I sunclock.py INPUTS trials 200 7   # results/trials.txt, about 20 minutes
python3 -I sunclock.py INPUTS controls       # results/controls.txt
python3 -I sunclock.py INPUTS score          # results/score.txt
python3 -I after.py INPUTS                   # results/after.txt
python3 -I starts.py INPUTS                  # results/starts.txt
python3 -I first_files.py INPUTS             # results/first_files.txt, needs the network
python3 -I check.py INPUTS                   # results/check.txt, the second agent's program
python3 -I review.py INPUTS                  # results/review.txt, checks after the review
python3 -I gulf_hours.py INPUTS              # results/gulf_hours.txt, the Gulf control by labelled hour
```

The run of T-2774 ([results](../../experiments/sun-clock/results/gale_shift.txt)) needs the programs of that page: `wind_table.py unpack WIND`, then `shift_wind.py WIND NEW HOURS`, then `gale.py TABLES NEW score`.

## Credit

- **Atlantic clicks:** Rebecca E. Cohen, Kaitlin E. Frasier, Simone Baumann-Pickering and John A. Hildebrand (2023), [data](https://doi.org/10.6076/D1WS32), CC0, and [paper](https://doi.org/10.3354/meps14396).
- **Hawaiian clicks:** Morgan A. Ziegenhorn and others (2022), [data](https://zenodo.org/records/7450093), [method](https://doi.org/10.1371/journal.pone.0266424), and [paper of 2023](https://doi.org/10.1002/ece3.9688), which draws hours in Hawaiian time. Sound archive: NOAA Pacific Islands Fisheries Science Center, [PIPAN](https://doi.org/10.25921/Z787-9Y54).
- **Gulf clicks:** John A. Hildebrand, Kaitlin E. Frasier and Sean M. Wiggins (2021), [data](https://doi.org/10.7266/n7-r2jy-s126), CC0.
- **White-sided dolphins:** Alksne, Kok, Agarwal, Frasier and Baumann-Pickering (2024), [data](https://doi.org/10.5061/dryad.95x69p8rj), CC0, and [paper](https://doi.org/10.1111/ddi.13903).
- **Ship surveys:** Lance Garrison, Debi Palka, Beth Josephson, Gina Rappucci, Laura Dias and Mike Simpkins, NOAA Southeast and Northeast Fisheries Science Centers, through OBIS-SEAMAP and GBIF, CC0. Each with its DOI in [stated.csv](../../experiments/sun-clock/stated.csv).
- **Azores:** José M. N. Azevedo, Marc Fernández and Laura González García, [MONICET](https://doi.org/10.14284/599). González García, Barata and Idárraga Garcés, [Futurismo](https://doi.org/10.15468/6stn22). Both CC BY-NC 4.0, counts only.
- **Chile:** Instituto de Fomento Pesquero and Subsecretaría de Pesca, [ASIPA](https://doi.org/10.15468/5zpesc), through GBIF, CC BY-NC 4.0, counts only.
- **Here:** [T-2784](https://github.com/DenisSergeevitch/whales2human/pull/2784) and [T-2636](../failed/pacific-pace-hour.md) checked clocks in this way before.
