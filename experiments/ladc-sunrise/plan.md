# Does the Gulf's quiet before sunrise hold with another team's recorders?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code. Committed before any count of sperm whale clicks by hour of day was made from these tables.

## Question

[T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) by @boris-timofeenko found that recorders on the slope of the northern Gulf of Mexico hear sperm whales a fifth to a third less often in the half hour before sunrise than an hour or two before or after. The drop was 19 to 35% where the bottom lies 685 to 1,100 m deep, and about 8 to 10% over 1,375 m and more. All of it came from two families of recorders. [T-2807](https://github.com/DenisSergeevitch/whales2human/pull/2807) by @QuiltyVal did not find it off California.

**A third team had recorders in the same Gulf in 2015: one over about 1,000 m of water and two over about 1,500 m. Does the first show the drop and do the other two show hardly any, on the same mornings?**

Why it matters here: this project asks whether one whale's sound changes what another does. A daily change that strikes all whales of a place in the same half hour looks like an answer when it is none. If it is real, listener tests have to take it off.

## What is foretold

| Place | Water, from the authors | Class | Foretold by T-2802 |
| --- | --- | --- | --- |
| W, 28.391 N 88.996 W | 1,000 m | shallow | **−25%**, as S9 over 1,067 m (MC over 980 m −20%, GC over 1,100 m −19%) |
| N, 28.630 N 88.524 W | 1,500 to 1,570 m | deep | **−8%**, all places over 1,375 m and more |
| S, 28.408 N 88.621 W | 1,500 m | deep | −8% |
| S again, 28.462 N 88.605 W, 2016 to 2017 | about 1,480 m (GEBCO 2020 grid, no report found) | deep | −8% |

The class was set from two papers and an inventory of the team, before the score: Table 1 of [a paper on beaked whales at the same moorings](https://doi.org/10.3389/fmars.2022.1014945) and the [inventory of the 2015 recordings](https://doi.org/10.7266/N7SJ1HMQ). The hydrophones hung about 250 m above the bottom at W and 500 m at N and S. In T-2802 they lay near the bottom.

## Closest results

- **T-2802** is the parent. Its windows, block of four mornings, comparison with both sides and limit of 3 clicks are taken over. It had looked at Mississippi Canyon in 2015, 83 km from W and 39 km from N. Nobody has looked at the hours of the tables used here.
- **[T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706)** (ours) used the same tables for clicks after a ship. It found that ships probably add false clicks, and that the clock is universal time.
- **[T-2833](https://github.com/DenisSergeevitch/whales2human/pull/2833)** (ours): the program behind the first tables of T-2802 hardly loses whales while dolphins click. That is another program than the one used here.
- In print, the authors show clicks per day and month and not per hour ([Li and others 2021](https://doi.org/10.3390/jmse9050454)). Merkens (2013) and others who saw something at dawn are listed on the page of T-2802.

## Data

| What | Source | Terms |
| --- | --- | --- |
| Clicks a minute at W, N, S, 26 June to 25 October 2015, and at S again, 11 September 2016 to 30 January 2017 | Kun Li and Natalia Sidorovskaia 2020, [GRIIDC R4.x261.000:0022](https://doi.org/10.7266/N7TM78RW) | see below |
| Events of clicks in three bands at eight of the ten recorders of 2015, found by another program | Chris Tiemann 2018, [GRIIDC R4.x261.000:0007](https://doi.org/10.7266/N76M34VG) | the same |
| Closest approaches of ships | our lists of T-2706, from public tracks of NOAA and BOEM | US public domain |

Checksums: [inputs.sha256](inputs.sha256). **Terms:** the page of the data set and DataCite name none. The [general terms](https://www.griidc.org/terms-and-conditions/) of the archive say that its data are "in the public domain through a CC0 license" (the link behind these words leads to CC BY 4.0, the next paragraph links CC0). We publish derived counts with credit, which both allow. The archive "encourages" users to write to the authors first. We have not.

**How clicks were found.** Energy at 3 to 20 kHz stands 10 standard deviations above the mean of its 10 minutes, and not at 25 to 55 or 60 to 90 kHz, where dolphins would show. Because the bar follows the noise, loud dolphins or many near whales can hide clicks.

**Is the table "W" really from W?** The inventory says that the W mooring (recorders 7 and 8) was lost at sea. Yet the table of 2020 has four months for W. We compared the tables with the event files of each recorder, all hours together ([origin.py](origin.py), [output](results/origin.txt)):

| Table | Agrees with recorders (rank correlation, 5-minute bins) | With the others |
| --- | --- | --- |
| N | 3 and 4: .72, .73 (1: .51, 6: .16, both with gaps or few events) | .00 to .10 |
| S | 2 and 10: .72, .59 | −.02 to .17 |
| **W** | **5 and 9: .80, .77** | −.06 to .00 |

The inventory puts recorders 5 and 9 at a third northern mooring, 2.5 km from 3 and 4. Two recorders so close would hear the same whales: 1 and 3, on one northern mooring, agree at .65, and 3 with 4, on two of them, at .79. Recorders 5 and 9 agree with these at .02 or less. Ships point the same way. After an hour without clicks the W table shows clicks in 51% of the 5-minute bins around a ship within 3 km of **W** (15% at the same moments of other days, 21% at most; 13 ships), and in 2% around a ship at **N** (7 ships). So recorders 5 and 9 most likely stood at W, and a northern mooring was the lost one. This also puts the clock of W on universal time, as the readme says. Tables and event files agree best without any shift in time.

**What was seen before this plan:** the coverage, the shares of minutes with clicks, the comparisons above, and the spread of the measure at false sunrises (hours not printed). **Not seen:** the hour of day of anything in these tables.

## Counts before the score

[results/count.txt](results/count.txt)

| Place | Days in the table | Days recorded | Minutes with 1, 3, 6 clicks or more | Mornings with all 132 minutes |
| --- | ---: | ---: | --- | ---: |
| W | 121 | 115.4 | 43%, 30%, 21% | 115 |
| N | 121 | 117.1 | 39%, 26%, 18% | 117 |
| S | 121 | 116.1 | 31%, 19%, 13% | 116 |
| S again | 142 | 140.2 | 44%, 33%, 25% | 139 |

"Recorded" is our reading: more than 12 hours without a click counts as an outage, as in T-2706. 115 mornings have all minutes of all three windows at all three places. No choice of mornings by whales is made: a morning without whales adds nothing to either side.

## Rules

- **Unit:** a minute. It counts if it holds **3 clicks or more**. This is the limit of the votes in T-2802. It also leaves out most lone false clicks. There a piece had 7 seconds, here the table gives whole minutes.
- **Windows**, as in the program `bydepth.py` of T-2802: *dawn* from 42 to 6 minutes before sunrise, *before* from 132 to 84 minutes before it, *after* from 42 to 90 minutes after it. Sunrise by the short NOAA formula at each place, rounded to the minute.
- **Change** = share at dawn / mean of the shares before and after − 1, all mornings summed.
- **Mornings:** 27 June to 25 October 2015, only those with all 132 minutes at W, N and S.
- **Range:** blocks of four mornings in a row drawn again 10,000 times, the same blocks for all places. **p of the drop:** the signs of whole blocks turned at random, one-sided, on the differences of each morning.
- **Main measure:** the change at W minus the change at N and S together.

| Answer | Condition |
| --- | --- |
| **As foretold** | W is below the mean of both sides (p < .025) and below each side alone (p < .10 each), **and** W falls more than N and S (one-sided p < .05) |
| **Shallow half only** | the first holds, the second does not: the drop is there, whether deep places have less of it is open |
| **Not as foretold** | the first does not hold and the 95% range at W excludes a drop of 15% or more |
| **Cannot tell** | anything else |

Dawn must be below *each* side because T-2802 found in the Atlantic that a plain step at sunrise lies below the mean of its sides without being a hole.

## Can the test see it? Can it be fooled?

[results/trials.txt](results/trials.txt). 300 made-up sets a row. The real counts are taken at false sunrises, 3.5 hours or more from the true sunrise and sunset, another hour for each block. So the whales' own rhythm, their visits of many hours and the shared busy days stay. Losses are planted in stretches of 6 minutes, and minutes with 1 or 2 clicks are left as they are.

| Planted | as foretold | shallow half only | not as foretold | cannot tell |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 0.01 | 0.00 | 0.76 | 0.23 |
| 20% lost at W, 8% at N and S | 0.34 | 0.40 | 0.01 | 0.25 |
| **25% at W, 8% at N and S, as foretold** | 0.60 | 0.33 | 0.00 | 0.07 |
| 35% at W, 8% at N and S | 0.96 | 0.04 | 0.00 | 0.00 |
| 25% at W, nothing at N and S | 0.85 | 0.09 | 0.00 | 0.06 |
| 20% at all three | 0.03 | 0.75 | 0.01 | 0.21 |
| 8% at all three | 0.02 | 0.08 | 0.31 | 0.60 |
| 12% at W, 8% at N and S | 0.07 | 0.21 | 0.10 | 0.62 |
| False: 40% lost by night at W, less and less until day | 0.00 | 0.00 | 0.61 | 0.39 |
| False: 30% lost at W until sunrise, then nothing (a step) | 0.04 | 0.01 | 0.01 | 0.94 |
| False: the same step at all three | 0.02 | 0.04 | 0.01 | 0.93 |
| Nothing, one false hour for all mornings (40 hours) | 0.00 | 0.00 | 0.80 | 0.20 |

- **A drop of 25% at W is found in 93% of the sets** (first two columns) and never called "not as foretold". A drop of 20% is found in 74%.
- **The difference is harder.** The foretold 25% against 8% is confirmed in only 60%, for the measure has an error of about 8 points and the foretold difference is 17. So "shallow half only" would not speak against T-2802.
- **False alarms:** "as foretold" in 0 to 4% where nothing or something else was planted, 7% for the near miss of 12% against 8%.
- We tried p < .05 for each side alone too: 88% instead of 93% found, false steps 2% instead of 4%.
- Two other units were weighed before the plan by their error at false sunrises: 5-minute bins with any click are filled 69% of the time at W and would hide a part of a drop, those with 20 clicks have a larger error.

## Reported without a verdict

1. Each place alone, and S again in 2016 to 2017.
2. Other limits of T-2802: 1 and 6 clicks a minute, 5-minute bins with any click and with 20.
3. **Ships:** without the minutes within 45 minutes of a ship of T-2706 (within 6 km, 5 knots or more). Its list has no ships for January 2017.
4. **Dolphins:** without 5-minute bins in which either recorder of the place has 10 or more clicks in events that reach the high bands (types 4 to 7 of the event files). And the dolphins' own change at dawn. Recorder 10 at S has six times as many such events as recorder 2 beside it, so S loses good bins here.
5. **A second program on the same sound:** low events (types 1 and 3) with 15 or more clicks in 5 minutes, mean of the two recorders.
6. Both halves of the summer.
7. **Mirror:** the same windows at sunset, and turned round in time (the half hour after sunset).
8. **False sunrises:** 43 moments from 11.5 hours before to 12 hours after sunrise, in steps of half an hour, except those within an hour of it. How many are as low as the true one?

A second count straight from the table, with another formula for the sun and other tests, is in [check.py](check.py).

## What it cannot show

- **That depth is the cause.** There is one shallow place. If only W drops, the place may do it, or its shallower hydrophone. The words will be "as foretold", not "because of depth".
- **New whales.** The nearest recorder of T-2802 (S9, read in other years) lies 30 to 35 km from each of the three places, and Mississippi Canyon was read in the same summer. New are the instruments, the program and the places.
- **What the whales do.** Fewer minutes with clicks can be fewer whales, silent whales or whales harder to hear. No whale is known by name, and nothing here is about one whale answering another.
- One summer. The drop may differ by season.

## Commands

Python with numpy, one processor, seconds to minutes.

```sh
python3 -I origin.py R4.x261.000.0022.zip EVENTS_DIR ../ship-passes/passes_2015.csv     # a minute
python3 -I dawn.py R4.x261.000.0022.zip count
python3 -I dawn.py R4.x261.000.0022.zip trials 300 3
python3 -I dawn.py R4.x261.000.0022.zip table windows.csv.gz EVENTS_DIR ../ship-passes/passes_2015.csv ../ship-passes/passes_2016.csv
python3 -I dawn.py windows.csv.gz score        # needs only the small table
python3 -I check.py R4.x261.000.0022.zip
```

The two ship lists are on the branch of [T-2706](https://github.com/NikitaZhidkov/whales2human/tree/research/ship-passes/experiments/ship-passes) and not yet on main.

## Notes added on 25 December 2026, after the score and the review

The plan above is unchanged. Read it with these corrections:

- "Limit of 3 clicks taken over" is true of the number only. T-2802 asks for 3 clicks in 7 seconds, this test for 3 in a minute.
- The forecast and the description of T-2802 follow its version `a74c7736f`. It has since called S6 open and gives about −10% for deep water.
- S6 was compared there with hours 3 hours away, not "an hour or two".
- MC lay over 980 m until 2013 and over 800 m from 2014, so also in 2015.
- The depth of "S again" stands in Table 1 of Li and others 2021: 1,500 m.
- Later programs: [after.py](after.py), [check_review.py](check_review.py) (the reviewer's) and [corrections.py](corrections.py). Outputs in [results/](results/).
