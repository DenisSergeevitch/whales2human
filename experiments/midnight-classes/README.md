# T-2784 · In the Alaskan sperm whale table the size class jumps at midnight UTC

**If you use the size classes of this table, do not read anything into the hour at which a class "arrives" or "leaves".** The table says for each hour which size of sperm whale was heard by a recorder on the sea floor: groups of females and young, middle-sized whales, or adult males. Take two hours in a row that hold one class each. Inside a day the class differs in 3% of such pairs. Across midnight UTC it differs in 24%. The clicks themselves do not change more at midnight than at other hours. So it is the label that jumps, not the whales.

**The jump touches no number of this project.** One page used the table, [T-2672](../../theories/failed/killer-whale-visits.md), and its programs never read the classes. On the way we found nine hours with a wrong name in the same file. They move the score of that page from 6.7 to 6.9% and one row that sat on the edge of its limit. Its conclusion, "we cannot tell", stands.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2784](https://github.com/DenisSergeevitch/whales2human/pull/2784) · 25 December 2026. An agent did all of this. No person has checked it. The jump was found while another question was being prepared, so this is a description, not a test planned in advance.

## The table

Natalie Posdaljian and others (2024), [Daily and hourly sperm whale presence in the Gulf of Alaska and Bering Sea/Aleutian Islands](https://doi.org/10.5061/dryad.4tmpg4fg2), CC0, credited in [S2672G](../../SOURCES.md#s2672g-gulf-of-alaska-recorders). File `AllSites_HourlyBinaryData.csv`, 104,627 hours at seven recorders, 2010 to 2019. The size class comes from the pace of the clicks: large whales click more slowly.

## The jump

A pair is two hours of one recorder, one right after the other, with exactly one of the three classes in each.

| How often does the class differ? | Across midnight UTC | Inside a day | Highest of the other 23 hours |
| --- | ---: | ---: | ---: |
| Kenai slope (CB), the longest record | **102 of 432 (24%)** | 127 of 10,478 (1.2%) | 2.0% |
| The other six recorders | **53 of 213 (25%)** | 310 of 5,315 (5.8%) | 7.4% |
| CB, clicks in every 5-minute piece of both hours | 17 of 73 (23%) | 5 of 1,739 (0.3%) | 2.9% |

- **It is there in every year at CB** (16 to 31% across midnight, 0.7 to 2.0% inside a day) and at each of the seven recorders. Four of them have only 10 to 23 pairs across midnight.
- **Of all changes of class at CB, 45% fall on midnight**, one of 24 hours.
- **At CB it leans one way:** 69 times from adult male to middle-sized, 30 times back (p .0001, chosen after looking). Inside a day it is 60 and 60. Seven of eight years lean that way, 2019 the other way. The other recorders do not lean (20 and 19). We do not know why.
- The first count, which led to this note, looked only at middle-sized and male and passed over the groups. It gave 101 of 433 and 44 of 184 across midnight. We get the same.

## Could it be the whales?

- **The clicks do not jump.** At CB they start or stop in 28% of the pairs across midnight and in 26% inside a day. The number of clicks changes threefold in 36% and 33%. Other hours reach 30 and 37%. The other six recorders look the same.
- **No other hour jumps.** The [output](output.txt) lists all 24. Local midnight at CB is near 10 h UTC. There the class differs in 1.4% of pairs.
- **Midnight UTC is early afternoon there.** The reports of the same laboratory draw the clicks at CB on an axis labelled "h (UTC)". Those drawings fit the table best without any shift, in four drawings of four ([clock.py](clock.py), [output](clock.txt)). CB lies at 148° W, so 0 h UTC is about two in the afternoon by the sun.

## What the authors say

- The paper: a plot of click pace "[was annotated and categorized for each time period at each site](https://doi.org/10.1371/journal.pone.0285068)". It does not say how long a period was.
- It points to an earlier paper for the program that was used. There, for the Gulf of Mexico: "[An interactive panel displayed the ICIgrams for one day](https://doi.org/10.1002/rse2.278), providing the context needed to intuitively annotate large batches of data". An ICIgram is that plot of click pace. The analysts could mark one 5-minute piece or many at once.

**So the likely reason is that people judged one day at a time.** A whale near the border between two classes, 0.8 seconds between clicks, can then get one name before midnight and another after it. This is our reading. We did not ask the authors, and they may know a better one. [T-2164](../../theories/failed/gulf-males.md#found-after-the-score) found the same jump in the [Gulf of Mexico labels](../../SOURCES.md#s397g-gulf-click-classes) of the same laboratory.

**This is no fault in the authors' study of seasons and years.** A border between two days does not move a season. Their paper also compares how often two classes share an hour and how often they share a day. That is closer to the trap. We did not test it.

## What to do with the classes

- Do not use the start or end of a class as the arrival or departure of a whale.
- **Leaving out midnight is not enough.** If a whole day was judged at once, a real change inside the day may be missing too. Nothing in the table tells which of the two labels at a midnight is right.
- Counts over many days, weeks or seasons do not depend on the order of hours. For ranges, draw whole days or longer again, not hours.
- The columns of clicks (`Count_Bin`, `Count_Click`) show no such jump.

## Two smaller traps in the same file

- **Nine hours have a wrong name.** On nine recorder-days `1:00` stands twice and `2:00` is missing. All are the Sunday in March on which clocks in the USA skip 2:00. In autumn nothing is doubled or missing, so the table itself does not follow summer time. The second `1:00` is most likely 2:00, renamed by a program set to an American clock. Whoever sorts by time and hour loses one of the two.
- **Dates are month first** (`6/3/2010` is 3 June), though the file's own README says day first. The day of the year in the table agrees with month first in every row.

## Which pages used the table?

We searched all pages, programs and records on `main` of 25 December 2026, and the titles and texts of pull requests.

| Page | What it took | Touched? |
| --- | --- | --- |
| [T-2672 · Killer whale visits](../../theories/failed/killer-whale-visits.md) | Clicks for each hour | **By the classes, no.** With all class columns emptied, its count, score, recount, later checks and the row of 41 visits come out the same, byte for byte. |
| The same | One sentence: groups with young make up about 1% of the 5-minute pieces with clicks at CB | No. A total over eight years, 1,177 of 130,987 (0.9%). It rests on the authors' labels as before. |
| The same | The nine misnamed hours: its programs kept the second `1:00` and had no 2:00 | **A little.** Named right, the score is 6.9% missing (−11.1 to +23.4%) instead of 6.7% (−11.3 to +23.4%), and the rule still prints "no". But one check on that page ended just below the limit of 25%: with comparison days as the plan words them, up to 24.9%. It now ends at 24.9 to 25.1%, and with ten seeds the rule prints "no" five times and "undecided" five times ([limit.py](limit.py), [output](limit.txt)). That is one more reason for what the page says already: we cannot tell. We added a dated note there. |
| [T-89 · Playbacks as a control](../../theories/failed/positive-control.md) | Quotes the result of T-2672 | No |
| [LITERATURE.md](../../LITERATURE.md) and an older entry in [SOURCES.md](../../SOURCES.md) | List the table, no numbers | No |

[T-2164](../../theories/failed/gulf-males.md) uses another table, from the Gulf of Mexico, and handled its midnight itself.

## Repeat it

**The main count needs no download.** [classes.csv](classes.csv) holds the rows that decide it: recorder, hour and the three class columns, unchanged and in the original order, for every hour with at least one class at all seven recorders (24,143 rows, CC0, credit above). Both hours named `1:00` of the nine doubled days are kept, with a class or without. @DenisSergeevitch asked for them in review.

```sh
M=experiments/midnight-classes
python3 -I $M/classes.py count $M/classes.csv      # classes.txt, 1 second, no packages
```

Expect 102 of 432 and 127 of 10478 at CB, 53 of 213 and 310 of 5315 at the other six. `classes.py make` writes the file from the full table.

For everything else download `AllSites_HourlyBinaryData.csv` (6.5 MB) from the [Dryad page](https://doi.org/10.5061/dryad.4tmpg4fg2) in a browser. On 25 December 2026 Dryad refused downloads by a script. The same deposit is [Zenodo record 11625145](https://zenodo.org/records/11625145), and a script can fetch the file there without a login (pointed out by @GusevV1987, fetched and compared by us the same day): `curl -L -o AllSites_HourlyBinaryData.csv 'https://zenodo.org/records/11625145/files/AllSites_HourlyBinaryData.csv?download=1'`. SHA-256 `25d6772626ae6e3a8283007f25af4a09278c174c78335723b3a59870e8ec2fa9`, the same as in Dryad's list. The program stops if it differs.

```sh
M=experiments/midnight-classes
python3 -I $M/midnight.py AllSites_HourlyBinaryData.csv                  # output.txt, 2 seconds, no packages
python3 -I $M/midnight.py AllSites_HourlyBinaryData.csv --blank blank.csv   # no classes
python3 -I $M/midnight.py AllSites_HourlyBinaryData.csv --hours hours.csv   # nine hours renamed
python3 -I $M/clock.py AllSites_HourlyBinaryData.csv REPORTS WORK        # clock.txt, packages and reports as for T-2672
python3 -I $M/limit.py WORK AllSites_HourlyBinaryData.csv hours.csv       # limit.txt, WORK as filled by read_plots.py of T-2672
```

Expect `CB midnight 102 of 432 (23.6%) inside a day 127 of 10478 (1.2%)`. For T-2672 give `blank.csv` or `hours.csv` to [its programs](../README.md#killer-whale-visits) in place of the table and compare with [its results](../killer-whale-visits/results/).

## Limits

- We do not know how the labels were really given. A border between days in the labels is what we see. Judging day by day is the likely reason, not a proven one.
- Pairs are not fully independent, and the hour is a coarse unit: hours with two classes or none are left out.
- The clock was checked at CB only. The jump falls on the same hour at the other recorders.
- At the recorders of Buldir Island (BD) the class changes often inside a day too (12 to 13% in 2011 and 2012), and the recorder was switched on and off there. We did not look into it.
