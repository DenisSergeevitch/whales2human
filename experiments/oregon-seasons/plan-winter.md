# Plan: is winter the low season off Oregon, when it is a high one off Monterey?

*Added on 30 December 2026, after the count: where this plan says that a whale is heard, or speaks of a file or a day with a whale, it means a mark of a program, off Oregon and off Monterey. [What such a mark is worth](analyst.md).*

29 December 2026, @lemonleks. Public at 11:36 UTC, before any file of these months was opened, and before the first test or the count of [the first plan](plan.md) was looked at. Changed at 12:09 UTC, still before any of these files was opened: the test of hearing uses files in which the rule hears no whale, and the station's pings are taken away at the period of each file. [Why](plan.md#what-the-first-version-gave-and-why-there-is-a-second).

**Why.** The first plan compares October to December with April to June. But off Monterey these two are not far apart. In the table of [Oestreich and others](https://doi.org/10.1186/s40462-024-00500-x), with 2016 counted like the other years, whales are heard on 54% of the days in October to December and on 44% in April to June. The gap between the other two quarters is larger: 54% in January to March and 32% in July to September. If whales go north for the summer and come back for the winter, one prediction is that off Oregon they are heard less in January to March than in July to September. We chose the first pair because T-1778 had seen it off Oregon in 2023 and 2024. What the whales do there in winter we do not know. T-1778 keeps 8 January to 24 March 2024 closed, and we have not found a published table.

## The question

**In the same three years: are the whales heard less in January to March than in July to September off Oregon?**

| Winter, January to March | Summer, July to September | Days | Files |
| --- | --- | --- | --- |
| 2017 | 2016 from 29 July, 2017 to 9 August | 71 and 82 | 183 and 204 |
| 2022 | 2021 from 27 August, 2022 to 18 August | 53 and 63 | 133 and 169 |
| 2023 | 2022 from 21 August, 2023 to 14 August | 73 and 68 | 182 and 175 |

- **One instrument in each line.** The hydrophone is replaced in summer. So each winter is held against the part of a summer before it and the part of a summer after it that the same instrument heard, all their days in one mean
- **The files** ([`winter.csv`](winter.csv)): one of five minutes every 520 minutes, counted from the first midnight of each stretch ([`more.py`](more.py)), on days with 100 files or more of full size and two or more on the grid
- None of them is among the 870 files of the first plan. They are exactly the 1,046 files of `more.csv`, which we had announced to be told beside it as a curve. Years, place and instruments are the same, so the two counts are not independent

## With the ears of the winter

Storms make winter louder, and a station that hears less then would make a season where there is none. So we lay trains of clicks into other files first, as in the second version of the first plan: 24 files of each season in which the rule hears no whale before ([`winter-pilot.csv`](winter-pilot.csv) is the order in which files are tried, and if a list runs out the rule stays open), the same eight trains, four levels and places.

- A line is used only if half or more of the loudest trains are found in winter and in summer. Else the rule stays open
- **Then every share of the summer is made smaller, as if it had been heard in winter.** We take the smallest ratio, trains found in winter to trains found in summer: over all levels together, and at each level at which summer finds half or more. The summer's shares are taken times this number, at most 1
- So a poor pilot does not stop the count, it makes the task harder. We will not lower the 15 points for it

## The rule

A file has a whale by the same steps as in the first plan: the rule of T-1778 for hydrophone 105, no knocking, files of 290 seconds or more, days with two files or more, the mean over the days. **It holds if, with the ears of the winter,**
- summer is above winter in all three lines, and by more than 15 points in the mean, and
- the parts of the summers before the winters lie above the winters in the mean of the three lines, and so do the parts after them. Else a change from year to year could look like a season
- **and if all this still stands after two judges:** two blind AI judges of different makers look at ten files with a whale of each season, or at all if there are fewer, and each share is taken times the part that both call a sperm whale

If not, it is open, not proved wrong. Counted once: `python3 winter.py count`, then `python3 winter.py judged`.

How often would it hold, before the judges (`python3 winter.py power`: runs of 5, 10 or 20 days drawn from T-1778's October to December 2023, 10%, and its July and August 2024, 43%, and made-up pilots):

| If in truth | It holds in |
| --- | --- |
| winter and summer are alike | 0 to 1% |
| they are alike, but a quarter of the whales are missed in winter | under 1% |
| they are alike, but half of them are missed | 0% |
| the difference is half of that of 2023 to 2024 | 36% |
| it is as large, 33 points | nearly always |
| it is as large, and a quarter of the whales are missed in winter | 95 to 96% |

**This table takes something for granted** (added on 29 December at 15:25 UTC, before the test of hearing of these seasons was read, on the advice of GPT-6.3 Astra; the rule is not changed). In its rows with whales missed, the trains that we lay in are missed as often as the whales. If that is not so, the test of hearing cannot help:

| If in truth | It holds in |
| --- | --- |
| winter and summer are alike, half of the whales are missed in winter, and all of our trains are found | 65 to 66% |
| the same, and a quarter of our trains are missed too | 13 to 14% |

Whales could be missed so if sound carries less far in winter, or if they click in another way. So even if the rule holds, it speaks of whales that are heard, not of whales that are there.

## What the test of hearing said, and what we add before the count

*Written on 29 December at 16:10 UTC, after the test of hearing was read (16:02 UTC) and before the count.*

**By the rule above the question stays open, whatever the count says.** In winter 2022 only 48% of the loudest trains are found ([`winter-pilot.txt`](winter-pilot.txt)), and half were asked.

| Percent of the trains found, from the faintest to the loudest | Winter | Summer |
| --- | --- | --- |
| 2017, and the parts of 2016 and 2017 | 21, 42, 67, 94 | 31, 44, 71, 79 |
| 2022, and the parts of 2021 and 2022 | 19, 27, 40, **48** | 27, 40, 65, 77 |
| 2023, and the parts of 2022 and 2023 | 27, 33, 52, 71 | 23, 35, 60, 81 |

**We can see why, and we can mend it** (this part was written anew at 16:17 UTC, still before the count). Nine of the 24 recordings of winter 2022 are from 29 January to 10 February, and in these nine the rule finds none of the 72 trains, not even the station's own ping. At 16:11 UTC we wrote here that the instrument had been deaf, and that we would leave such recordings out. That was wrong. **The sound is there, but one sample in every 476 is false:** it lies more than two million counts below the others, 135 times a second. It is the header of each packet, read as if it were sound: its three bytes hold a mark and the number of samples in this packet, 476 or 216, without one exception in two million. With each header one true sample is lost. All others hold the sea as before and after. OOI's archive has it so in all 35 files of the count from 28 January to 10 February 2022, and in none of the 19 that we looked at in the week before and the week after. The last good file before it begins on 25 January at 16:20 UTC. Then there are none until 27 January 20:16:37, and that one has the fault. The last one with it begins on 10 February at 19:50, the next at 19:53:33 is good.

**So we also count with these files mended, beside the verdict and without one of its own,** because we chose this after the test:
- **The mending** ([`mend.py`](mend.py)): each false sample becomes the mean of its two neighbours. A sample is taken for false only if it is more than 500,000 counts from the median, stands alone, and another one like it lies exactly 476 samples before or after. No other file has a hundred of them, so no other file is touched
- **Its control:** the same false samples are put into 24 good files, two with a whale and two without of each season of the first plan, and mended. Into the files without a whale our trains are laid before that, as if whales had clicked while the fault was there. We tell in how many the answer changes, each way. *(Read at 16:45 UTC, before the mended test and the count: in none of the 24 files. Of 96 trains laid in, 43 are found in the good sound and 42 in the mended one, two only before and one only after, [`mend-control.txt`](mend-control.txt).)*
- **The test of hearing** for winter 2022 is done with the same 24 recordings, the same trains, places and levels, the nine mended. If the rule now hears a whale in one of the nine, it is passed over and the next file of the list is taken, as the plan says. *(Read at 17:18 UTC, before the count: in one of the nine, of 10 February, it hears a whale. So the next file of the list was taken, and the trains of the files after it moved up by one. In winter 2022 now 29, 50, 65 and 83% of the trains are found, in the summers beside it 27, 40, 65 and 77%. All six seasons find half or more of the loudest. The summers are taken times 0.94, 1.00 and 0.86, [`winter-mended-pilot.txt`](winter-mended-pilot.txt).)*
- **The count** has the same files and days as before, the 35 mended. No day is left out. Then the same 15 points and the same judges, who also look at every mended recording with a whale and at some without. *(At 17:28 UTC the program stopped before it printed any count, because it asked that no other file be without a ping. There is one, of 7 August 2016 04:00, some 30 dB louder than the others at 3 to 8 kHz. It does not have the fault and stays in the count as it is.)*

We will write: "by the plan open. With the faulty files mended, chosen before the count was read, …"

## What we will say

- **If both plans hold:** off Oregon, in these three years, whales were heard more in April to June than in October to December, and more in July to September than in January to March. In Monterey's published table, of partly other years, both differences go the other way. This does not put all four quarters in an order
- **If one holds:** which pair goes the other way than off Monterey, and which stays open

**Told beside it:** each part of each summer by itself, without the ears of the winter, and what the first plan tells beside its count, with calendar months of equal weight. The share of laid-in trains found at each level, and the contrast above the lowest level at which all six seasons find 90% or more of them, there and at all louder ones, or that there is no such level. This cannot turn an open result into one that holds. And both places on the days for which the table of Monterey has an answer (`python3 winter.py monterey`), without a verdict.

Also told beside it (added at 15:25 UTC, as above):
- **All recordings with a whale looked at by both judges,** not only ten of a season (added at 15:53 UTC, before the test of hearing or any answer was read), with ranges by redrawing the days, as in [the first plan's page](README.md#what-came-out). There this took three points away: 15.5 with ten of a season, 12.6 with all. If the rule holds with ten and not with all, the page will say so in its first lines
- **The wind** at the buoy about 1 km away: recordings with a whale and laid-in trains found at 5 m/s or less, up to 10, and over 10, and the difference of the seasons at the same winds (`python3 weather.py FOLDER winter`). Of the recordings of winter 54 have more than 10 m/s, of those of summer five. The buoy has no wind before October 2016
- **Rhythms like a machine's** in the trains that pass as whales, as in the first plan (`after.py rhythm OUT winter`)
- **For Monterey:** the days with 23 recorded hours or more by themselves, and the parts of the summers before and after the winter apart. The hydrophone there was replaced on 13 June 2017, between the winter and the later part of that summer. A day with sound but without an answer stops the program

## What it cannot tell

As in [the first plan](plan.md#what-it-cannot-tell): that whales move from one place to the other, how many there are, how far the station hears, or what is special in these three years. A quarter with few detections is not a quarter without whales.

*GPT-6.3 Astra stopped the first version of this plan. It let years of different numbers look like a season, and a loss of hearing at one level pass unseen.*
