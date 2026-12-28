# Plan · Do boats off the Azores meet more sperm whales at once in the afternoon than in the morning of the same day?

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · 25 December 2026 · written before any group size was split by hour

## Question

Sperm whale families spread out to hunt and come together at the surface to rest, touch and call. Textbooks say that they come together "often in the afternoon". [T-2543](../../theories/current/afternoon-gathering.md) tried to check this off Dominica and could not settle it. What was left is a lead, chosen after the score: clusters of **four or more** adults were 2.8 times as likely at 16:30 as at 7:30 (1.2 to 6.3). It asked for about twice as many days and for blocks of hours fixed beforehand.

**Here:** whale-watch crews off the Azores write down the time and the number of whales of each meeting. On days when one firm met sperm whales both before 12:00 and after 14:00, are meetings of four or more whales more frequent after 14:00?

**Why it matters.** Codas, the short click patterns of this project, belong to gatherings. If gatherings have an hour, "after the call she did X" may be only the hour. A yes says how much to correct for. A no at this size frees many pages from the worry.

No sound, no caller and no listener is tested.

## Closest results

- [T-2543](../../theories/current/afternoon-gathering.md), Dominica, 376 days. Shares no day and no place with this table.
- [T-2780](https://github.com/DenisSergeevitch/whales2human/pull/2780) and [T-2777](https://github.com/DenisSergeevitch/whales2human/pull/2777), own open studies, use the same Azores tables for other questions (the crews' word for what whales do, at two places at once; meetings after pilot whales). Neither looked at the number of whales by hour.
- In print: [Whitehead and Weilgart 1991](https://doi.org/10.1163/156853991X00328), Galápagos, 87 days, a peak in late afternoon. [Milligan 2013](https://dalspace.library.dal.ca/bitstreams/8cc594c3-8a2f-4a83-82af-5faa3fcc3901/download), Dominica, 2.9 times as much socialising at 15 to 18 h as at 6 to 9 h, most at 12 to 15 h. A search on 25 December 2026 with two engines found no such count for the Azores.

## Data

| Table | Used for | Terms |
| --- | --- | --- |
| MONICET, archive of 31 March 2023, [doi 10.14284/599](https://doi.org/10.14284/599), Azevedo, Fernández and González García, [paper](https://doi.org/10.3897/BDJ.11.e106991). Eleven firms, 2009 to 2020 | the answer | CC BY-NC 4.0 |
| Futurismo Azores Adventures, São Miguel, 2008 to 2018, [doi 10.15468/6stn22](https://doi.org/10.15468/6stn22), González García, Barata and Idárraga Garcés | the same rule a second time | CC BY-NC 4.0 |
| 41 ship surveys of NOAA through GBIF, [list with DOI](surveys.csv) from [T-2808](https://github.com/DenisSergeevitch/whales2human/pull/2808) | shown, no answer | CC0 (sets), rows partly CC BY-NC |

[Checksums](inputs.sha256). We publish counts only. Both Azores tables are in legal time of the islands (T-2808). The second table is another crew, but partly the same days and the same whales. It is a second pair of eyes, not a second sea.

**Already seen.** Number of whales over the whole table, never by hour (four or more in 14.6% of meetings). Meetings by hour, by firm, year and month. How the total relates to the rows by age. Nothing else: no size, no state and no length of a meeting by hour, for any species.

## Counts

[supply.txt](supply.txt)

| | MONICET | Second table |
| --- | ---: | ---: |
| Meetings with sperm whales | 7,949 | 3,037 |
| No number | 28 | 131 |
| No time or place, or a night clock | 1 | 38 |
| Entered twice (same firm, within 3 minutes and 100 m) | 99 | 13 |
| Also in MONICET | | 239 |
| Left | 7,821 | 2,616 |
| **Main pairs: one firm, one date, both halves** | **756** | **345** |
| Dates, weeks | 537, 211 | 345, 186 |
| Meetings before 12:00, after 14:00 | 1,694 and 1,683 | 754 and 679 |
| ... with four or more whales | 510 | 162 |
| Pairs that can decide (some big, some not) | 282 | 100 |

So the main test uses 43% of the meetings of MONICET. The others lie between 12 and 14 h or on days when the firm met whales in one half only.

A scout counted 664 dates with a meeting in both halves by any firm. That is a side row here (663 without doubles). We compare within one firm, because firms count differently and go out at different hours.

## Rules

1. **Number of whales.** The crew's best estimate for the whole meeting. It counts young ones: where a calf was noted, the total equals adults + young + calves in 853 of 954 meetings. In the second table one meeting has a row for the total and rows by age. We take the total, or the sum of the rows without calves if the total is empty. A range such as 5-10 counts by its lower end, "1-30" as unknown.
2. **Big meeting:** four or more whales.
3. **Morning** starts before 12:00, **afternoon** at 14:00 or later, by the start of the meeting. Boats leave at about 9:00 and 13:30, so there is hardly a meeting between.
4. **Pair:** one firm, one date, at least one meeting in each half.
5. **Measure:** the odds of a big meeting in the afternoon over the odds in the morning, joined over all pairs by the rule of Mantel and Haenszel. For a pair with a big and b small meetings in the afternoon, c big and d small ones in the morning, n in all: sum of a·d/n over sum of b·c/n. 1 means no change. Only the same day and the same crews' firm are compared, so season, year, place and firm drop out.
6. **Range:** 95%, 4,000 draws of whole weeks (Monday to Sunday). Seed 20261225.
7. **Control:** Risso's and common dolphins met by the same boats, same rule (pairs of firm, date and kind). "Big" is the size nearest to the same share, 14.6%: 24 or more Risso's, 70 or more common dolphins. The weeks are drawn together with those of the sperm whales. In the second table 30 and 80.
8. **Days with one half only.** Firm-days with sperm whales in the morning only, against firm-days with sperm whales in the afternoon only, of the same firm and month. No meeting of the main test is in here (1,865 and 960 meetings, 82 months). Whole months are drawn.

## Answer, fixed now, checked in this order

| Answer | When |
| --- | --- |
| **YES** | the range is above 1; the odds are at least **1.25** times; at least 1.15 remains without any one firm, month, year or island group; and the rise is larger than that of the dolphins (5% point of the quotient above 1) |
| **A RISE, whales or crews not told apart** | the same without the last condition |
| **NO** (no rise by half) | the upper end is below **1.5** |
| **CANNOT TELL** | anything else |

A yes is then read:

- **by the hour**, if the days with one half only show the rise too (range above 1);
- otherwise **"boats that go back to the big group are not excluded"**.

The second table gets the same rule and its own answer. The answer of this study is that of MONICET.

**Why 1.25 and 1.5.** We put T-2543's own photographs through these halves ([dominica.txt](dominica.txt)): 20-minute steps from 9 to 12 h against 14 h and later, on the same date.

| Dominica, 200 days | Afternoon odds |
| --- | ---: |
| Four or more adults in one cluster, the lead | 2.23 (1.05 to 5.95) |
| Four or more adults in all clusters around the boat, nearer to what a crew notes here | 1.49 (0.84 to 2.72) |

Boats here meet hardly any whale before 9, the hours in which T-2543 saw fewest gatherings. So the 2.8 of the lead would look like **1.5 to 2.2** in this table. A "no" excludes that. 1.25 is the smallest rise we would ask others to correct for: it moves a share of 15% to 18%.

## Rivals

| Explanation | Main | What tells it apart |
| --- | --- | --- |
| Whales gather by the hour | up | up on days with one half only, and against the next morning |
| The afternoon trip goes back to the big group of the morning | up | days with one half only: 1. Also "different firms", and "nearest meetings 5 km apart or more" |
| Crews count more whales, or stay longer, in the afternoon | up | the dolphins rise too; mean sizes; length of meetings |
| Crews write a scattered group as several meetings in the morning and as one in the afternoon | up | largest meeting of each trip; four or more against two and three |
| Wind and light change what can be seen | up or down | same Beaufort class, same visibility class |
| Whales that hunt side by side, not a gathering | up | **not told apart by numbers.** The crews' word (resting or socialising) is shown |

## Planned side rows, no part in the answer

All firms of one island group; all of one date; **mirror: the afternoon against the next morning of the same firm (597 pairs)**; two, three, five, six, eight or more whales; four or more adults where adults were counted; lone whales left out; largest and first meeting of each trip; the rows named under "rivals"; meetings of 10 minutes or more; no calf; 2009 to 2016 and 2017 to 2020; each island group; July and August; **three-hour blocks (6 to 9, 12 to 15, 15 to 18, 18 to 22) against 9 to 12**; resting or socialising in the crews' words; four kinds of dolphins alone; ship surveys.

About 45 rows. One in twenty would leave out 1 by chance.

No part is held back. Nothing in the rule was chosen on these numbers, so every year is new. The two spans of years are shown.

## What could this study detect? Can it be fooled?

[trials.txt](trials.txt), 400 made-up tables a row, seed 11, the whole rule with 400 draws of weeks. "Real days, halves swapped" keeps every real meeting and lets chance decide for each date which half is called afternoon. "Invented" draws big meetings at random, with days, trips and firms that differ. Then something is planted. Percent of tables, MONICET:

| Made-up world | YES | A rise, not told apart | NO | Cannot tell | Days with one half only above 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| No change, real days, halves swapped | 1 | 0 | 89 | 10 | 3 |
| No change, invented, crews and days differ | 0 | 0 | 95 | 5 | |
| No change, invented, days differ much | 0 | 1 | 89 | 9 | |
| Rise 1.25 | 26 | 15 | 25 | 34 | 42 |
| **Rise 1.5, the lower size of T-2543 here** | **81** | 14 | **1** | 4 | 91 |
| Rise 1.75 | 96 | 4 | 0 | 0 | 100 |
| Rise 2 and more | 100 | 0 | 0 | 0 | 100 |
| Rise 1.5 that comes only on a quarter of the dates | 76 | 16 | 1 | 6 | |
| *Artefact:* all crews count 1.3 times as many of every kind later | 11 | 89 | 0 | 0 | |
| *Artefact:* the same, 1.15 times | **42** | 19 | 9 | 30 | |
| *Artefact:* 1.3 times, sperm whales only | **96** | 4 | 0 | 0 | |
| *Artefact:* 30% of afternoon meetings are the biggest group of the morning again | **44** | 15 | 8 | 33 | |
| *Artefact:* 60% are | **99** | 0 | 0 | 0 | |
| *Artefact:* a lone whale is half as often written down later | **30** | 18 | 14 | 38 | |

- **Without a cause the rule is safe.** A false yes in at most 1 of 100 tables.
- **A rise by half is found** in 81, or 95 with the weaker answer. It is called "no" in 1. A rise by a quarter is called "no" in 25, so a "no" speaks against a half, not against a quarter.
- **A yes can be fooled, a no hardly.** Every artefact we thought of makes a rise. Boats that go back give a yes. Therefore the days with one half only decide how a yes is read. They have no morning meeting of that firm. A small shift in counting (1.15) is not seen by the dolphins, because crews round dolphins to tens. The row of mean sizes is there for that. Counting that changes for sperm whales alone is not caught by anything here.
- **What could hide a rise?** Crews who miss or merge whales more in the afternoon. The dolphins would then fall.
- **The second table is weaker:** a rise by half gives a yes in 49 and "no" in 1. Without a change "no" comes in about half.

**Decision before the score:** go on. The size at stake is found in four of five tables.

## What it cannot show

- **A meeting is what a crew saw around the boat.** It is no cluster of whales side by side. Hunting whales that have drawn together count as well.
- Hours before 9, between 12 and 14, after 18, and the night. A peak at midday cannot be told from a rise.
- Lookouts on land find the whales and firms choose what to show. How they choose is not recorded.
- Not why, and nothing about codas.

## Replay

```sh
python3 -I experiments/azores-afternoon/hours.py supply   MONICET FUTURISMO
python3 -I experiments/azores-afternoon/hours.py dominica PHOTOS.xlsx experiments/afternoon-gathering/afternoon.py
python3 -I experiments/azores-afternoon/hours.py trials   MONICET FUTURISMO 400 11
python3 -I experiments/azores-afternoon/hours.py rehearse MONICET FUTURISMO SHIPS.jsonl experiments/azores-afternoon/surveys.csv
python3 -I experiments/azores-afternoon/hours.py score    MONICET FUTURISMO SHIPS.jsonl experiments/azores-afternoon/surveys.csv
```

MONICET and FUTURISMO are the unpacked archives. Needs numpy. The scoring was rehearsed only on numbers dealt out again at random among all meetings of a kind.

Added after the score: `python3 -I experiments/azores-afternoon/after.py MONICET FUTURISMO` and `python3 -I experiments/azores-afternoon/recount.py MONICET`.

## Added on 25 December 2026, after the score

The plan above is unchanged. The score is in [output.txt](output.txt). One planned side row rose clearly: crews of MONICET write "resting" or "socialising" 1.48 times as often after 14:00 (1.17 to 1.87). It was one of some 45 rows. So it needs another table.

**A second try, fixed before the words of the second table were split by hour.** We have seen only how often each word stands in that table.

- Meetings of the second table with sperm whales and at least one word for what the whales did. A meeting counts if **"Resting" or "Socialising"** is among its words. "Logging" (lying at the surface) does not count, because whales log between two hunting dives and the word stands beside "Fluke" in most meetings.
- Same pairs, same measure, same range.
- **Seen again** if the range lies above 1. **Not seen** if the upper end is below 1.48. Else cannot tell.
- Shown beside it: the same words for common dolphins of the same firm, and the reverse for sperm whales: "Fluke", "Mid-water dive" or "Foraging" named.

## Added on 25 December 2026, after the review

Nothing above is changed. Four of its sentences are wrong or too strong. The [page](../../theories/failed/azores-afternoon.md) has the corrected reading.

- **"Season, year, place and firm drop out"** (rule 5). Place does not. The two halves lie 10 km apart in the middle pair.
- **"Boats here meet hardly any whale before 9"** is true by the clock only. By the sun two thirds of the morning meetings lie before 9. The clock runs almost two hours ahead of the sun off the Azores and a quarter of an hour off Dominica, so the same clock hours were not the same hours of the day.
- **"The 2.8 of the lead would look like 1.5 to 2.2."** The ranges are wide (0.84 to 2.72 and 1.05 to 5.95), and with whole years side by side the same output gives 1.19 and 1.67.
- **"A yes can be fooled, a no hardly."** Afternoon crews who miss 3 to 4% of the whales would turn this NO into "cannot tell".

**"Eleven firms"** in the table of data is the number that met sperm whales in the archive. Ten of them are in the 756 pairs. (Seen by @DenisSergeevitch, 25 December 2026.)
