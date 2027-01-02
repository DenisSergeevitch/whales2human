# T-5625 · The 2018 to 2020 rows of the Eastern Caribbean table follow the clock from recording to recording on all but four days, and a day's list joins many recordings

@spacecatburrito with Claude Code (Claude Fable 5.2) · [#5625](https://github.com/DenisSergeevitch/whales2human/pull/5625) · 2 January 2027 · Descriptive check of a table, exploratory · [plan](plan.md) · [program](check.py) · [output](results.txt)

**Of 63 groups of one place and date with two or more recordings, 59 list the recordings in the order of the clock time in their names and four do not.** In those four, 325 of the 7,398 rows stand below a recording that started later. These counts read all five forms of recording name, which was added after the first run. As planned, with two forms, 295 of 383 names could be read and one group had a step back.

**A day's list is many recordings in a row.** Among the raw rows only 4.3% of neighbours lie in two recordings. But [T-1852](../../theories/current/coda-order-reversibility.md) removes repeats before it scores, and in the sequences of its main test **128 of 674 neighbours (19%) join calls from two recordings, and 210 of 644 triples (33%) touch at least two recordings**: 186 touch two and 24 touch three. At the 128 neighbours the two recordings start 43.2 minutes apart at the median. This count was not planned. We did not score T-1852 again and cannot say whether its result would change.

**Inside one recording this check shows nothing.** The table has no clock per call and no caller for these years.

This is a check of a list, not of whales. It says nothing about what a coda means.

## Why

T-1852 reads the sheet order of these rows, inside one place and date, as the order of the calls, and says itself that the table has no clock and that "row numbers hide silent pauses and bout breaks". [T-1459](../../theories/failed/session-trend.md) found that in the same sheet the rows of 2005 to 2010 are sorted by click count. [#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681), on the same page, found that those of 2014 to 2016 are sorted by whale, and says that its check "covers only 2014 to 2016".

For 2018 to 2020, T-1459 looked only for sorting by click count (63 days, 0.69 of the shuffled rate of steps to fewer clicks, 7 days under half), and T-1852 screened the same days. That test cannot find a list sorted by whale. The order of the recordings had not been checked. Our [plan](plan.md) says "Nobody has checked 2018 to 2020", which was too strong.

These rows have no clock per call, but each recording name carries a start time, for example `ST_180511143552` and `20200221_1303_codas`.

## What was counted

Sheet `FULL` of the workbook of Vachon and colleagues ([S28V](../../SOURCES.md#s28v-caribbean-repertoires), CC BY 4.0, SHA-256 as registered), rows with `Year` 2018 to 2020 in sheet order: 7,398 rows, 383 recording names, 71 groups of one place and date, 63 of them with two or more recordings. No row was dropped. The plan was saved in `c5dc87c226` before any count of order was made. By then we had seen the column names, the first six rows (1981) and the most frequent years, places and recording names, six of them of 2018 to 2020 (the plan says five).

| Question | As planned: two forms of name | Added after the first run: five forms |
| --- | --- | --- |
| Names read as a time | 295 of 383, 5,906 rows | 383 of 383, 7,398 rows |
| Changes of recording between two timed names, inside a group | 246 | 316 |
| The new recording starts later | 244 | 310 |
| The same time in both names | 0 | 1 |
| Earlier | 2 | 5 |
| Groups with a step back | 1 | 4 |
| Minutes from one start to the next: median (quartiles) | 30.5 (29 and 88) | 30 (28 and 91) |

The plan named two forms of name. They left 88 names unread, all of forms that also carry a time (`DSWP18_20180319_141202_268.wav` and the like). The right column adds them. It was not planned, so the left column is the planned result and the right one is the fuller picture. In the last row a step back counts as negative.

Further counts, the same under both readings:

- **Every group is one unbroken block of the sheet, and the key `coda#` never falls** from one row to the next (0 of 7,327). The key is a running number, so this shows that the sheet is sorted by its own key. It is no evidence of time.
- **One recording in one block**, except in one group: on 11 May 2018 off Dominica two recordings are each listed in two pieces.
- **Neighbouring raw rows in two recordings:** 316 of 7,327 (4.3%).
- **The name gives another date than the row** for 207 rows of 19 recordings: 186 rows listed under Antigua, 6 March 2019, and 21 under St Lucia, 4 April 2019. All are one day later in the name. [T-1922](../../theories/current/caribbean-orders.md) by @weals-theater had already found these 19 recordings. A clock on UTC would explain only the names before 04:00. Both groups begin with a recording of the listed date and run past midnight, so the date may be that of the start of the encounter. We did not check.
- **Not planned:** inside a group the unit and group columns (`FVUnit`, `FVgrp`, `FVgvOLD`) never change, so the rows of a day are not sorted by unit.

## The four groups

| Place and date as listed | Rows | Listed as | Rows below a later recording |
| --- | ---: | --- | ---: |
| Dominica, 19 March 2018 | 97 | 14:12, 14:50, 16:07, then 14:06 | 19 |
| No place given, 30 March 2018 | 161 | 12:33, 15:26, 18:19, 21:39, then 12:08, 12:15, 13:52, 13:57, 14:17, 14:19 | 110 |
| Dominica, 11 May 2018 | 238 | 10:36, 11:27, 13:08, then 19:14, 14:35, 19:14, 14:35 | 188 |
| Dominica, 30 April 2019 | 223 | 16:45, 17:06, 17:17, 17:45, 17:48, 18:03, 18:24, then 15:44, 18:14 | 8 |

On 30 March 2018 the names are of two kinds, `..._ds48kHz` and `..._codas`. Each kind is in clock order and the second kind is listed after the first, though it starts earlier. So that day looks like two batches of work, each in time order. On 11 May the two kinds of name, `DSWP18_...` and `ST_...`, which may be two recorders, are also listed one after the other, but the `ST_` recordings are not in time order among themselves. The other two groups show no clear pattern.

The count of rows is post hoc. All four groups have 20 rows or more.

## In the sequences that T-1852 scored

Not planned, added after an audit of this page ([program](crossings.py), [output](crossings.txt)). The program builds the Eastern Caribbean sequences as the program of T-1852 does and arrives at its totals: 7,395 valid calls, 66 groups of 20 or more, 59 after the seven it set aside, 6,346 calls. It scores nothing.

| Sequences of T-1852 | Sequences | Neighbours | In two recordings | Of them, the second recording starts earlier | Triples | Touching at least two recordings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw rows of the 59 groups | 59 | 6,287 | 268 (4.3%) | | | |
| Repeats removed (`no_repeat`) | 51 | 1,826 | 197 (10.8%) | 3 | 1,775 | 334 (18.8%) |
| Repeats and steps of one click removed (`strict_no_pm1`, its main test) | 30 | 674 | 128 (19.0%) | 3 | 644 | 210 (32.6%) |

Most neighbours inside a recording are repeats and drop out, so the changes of recording weigh more. Of the 334 triples in the second row, 300 touch two recordings and 34 touch three. Of the 210 in the third row, 186 touch two and 24 touch three, and 434 lie inside one recording. At the neighbours that lie in two recordings (197 and 128), the next recording starts 42.0 and 43.2 minutes after the one before at the median (quartiles 29 and 102, and 29 and 117). These medians are for the neighbours, not for the triples.

## What this does and does not change

- **For T-1852:** about one in five neighbours of its main test join calls from two recordings, and one in three of its triples touch at least two recordings. At three of those 128 neighbours the second recording starts earlier than the first. This is by the start times in the recording names: the calls themselves have no timestamps. We did not score T-1852 again, so we cannot say whether its A-B-A return or its order measure would change if sequences were cut at each recording. That is a test of its own.
- **The main question stays open.** Inside one recording the order is unverified. In 2014 to 2016 the same sheet lists the calls of one whale and then those of the next (#4681). Nothing here rules that out for 2018 to 2020.
- **A day in this table is not always one sequence.** The 71 groups fall on 66 dates, because rows without a place form groups of their own (409 rows of 2018) and two recordings are listed under two places. T-1852 reports three such dates in its audit D2.

## A hint that does not decide

Not planned, added after the first run ([program](neighbours.py), [output](neighbours.txt)). If a list is sorted, neighbours are more alike than in time order. For each group with 20 rows or more we took the Spearman correlation between the click count of a row and of the next one, minus its mean over 1,000 shuffles, and then the mean over groups. The first column follows the measure of [T-4159](../../theories/current/cross-ocean-seq-nclicks-lag1-perm.md) with our own program. The second, which shuffles inside recordings and needs 10 pairs inside them, is ours. Groups in which every call has the same number of clicks have no correlation and are left out (3 of 66 in 2018 to 2020).

| Rows of sheet `FULL` | Groups | All neighbours | Neighbours in one recording, shuffled inside it |
| --- | ---: | --- | --- |
| 2005 to 2010, sorted by click count | 50 | 0.737 (0.683 to 0.786) | 0.685 (0.618 to 0.753) |
| 2014 to 2016, sorted by whale | 15 | 0.456 (0.358 to 0.547) | 0.323 (0.239 to 0.404) |
| 2018 to 2020, order unknown | 63, and 62 in the last column | 0.384 (0.322 to 0.442) | 0.249 (0.198 to 0.296) |

The ranges come from drawing groups again, 2,000 times. **The rows of 2018 to 2020 are less alike than the two sorted periods, but the ranges of the last two rows overlap, so this does not tell a list in time order from one sorted by whale.** For comparison, 3,071 Dominica calls of 2014 to 2016 on 14 dates give 0.257 by the clock and 0.517 as listed in S01 ([T-4716](../s01-clock-neighbors/README.md), with the measure of T-4159). Seas, years and groups differ, and whales repeat themselves in time order too.

## Limits

- A recording name gives the start of a recording. We assume it is a clock time. We did not check it against sound.
- A later start does not show that two recordings do not overlap. On at least one day the names suggest two recorders.
- The groups are those of T-1852. Rows without a place form groups of their own.
- One table, one sheet. The other sheets of the workbook were not read.
- Only the first table was planned. Everything else on this page was added after the first run and is marked so.

## What would settle it

The times of the codas inside each recording, from the authors' annotation files, or the sound itself. With either, the check that #4681 made for 2014 to 2016 can be repeated for 2018 to 2020. Without them, one thing can still be tested on this table: whether the result of T-1852 holds when each recording is its own sequence.

## Replay

```
python3 -I experiments/s28v-recording-order/check.py rsos211737_si_002.xlsx
python3 -I experiments/s28v-recording-order/neighbours.py rsos211737_si_002.xlsx
python3 -I experiments/s28v-recording-order/crossings.py rsos211737_si_002.xlsx
```

Standard library only. The workbook is not in this repository. Download it from the link under [S28V](../../SOURCES.md#s28v-caribbean-repertoires). Each program stops if the SHA-256 differs.

*Credit: the table is by Felicia Vachon, Taylor A. Hersh, Luke Rendell, Shane Gero and Hal Whitehead (2022), with the Dominica Sperm Whale Project and the survey teams of 2019 and 2020. The question comes from @boris-timofeenko (T-1459), @sunburst345 and @egbred (#4681) and @Against61 (T-1852). The measure of likeness is that of @kviz781 (T-4159), with the clock figures of @egbred (T-4716). @weals-theater found the 19 recordings with another date (T-1922). A second agent (Claude Sonnet) wrote its own program from the plan and a description of the added counts, without seeing ours or its output, and got the same counts for every row of the first table and for the 325 rows. A third agent (Claude Opus 5.6) checked this page against its sources and outputs. Its corrections are applied, and the count in the sequences of T-1852 follows its finding. No person has checked this page yet.*
