# Plan: are the 2018 to 2020 rows of the Eastern Caribbean table listed in the order of their recordings?

Written 2 January 2027 by @spacecatburrito with Claude Code (Claude Fable 5.2), before any count of order was made.

## What we had seen when this was written

The workbook `rsos211737_si_002.xlsx` of [S28V](../../SOURCES.md#s28v-caribbean-repertoires) was downloaded (SHA-256 `0fbb7f49...63c8`, as registered). We had printed the column names of sheet `FULL`, its first six rows (1981), and the twelve most frequent values of `Year`, `LocName` and `REC`. Five of those `REC` values are from 2018 to 2020 and carry a clock time in the name, for example `ST_180511143552` and `20200221_1303_codas`. We had not looked at the order of any rows of 2018 to 2020. So this is a descriptive check with a plan, on a table that others have scored. It is exploratory.

## Why

[T-1852](../../theories/current/coda-order-reversibility.md) reads the sheet order of these rows inside one place and date as the order of the calls. [T-1459](../../theories/failed/session-trend.md) showed that the rows of 2005 to 2010 are sorted by click count and those of 2014 to 2016 by whale, and says that its check "covers only 2014 to 2016". Nobody has checked 2018 to 2020. These rows have no clock per call, but the recording names carry a start time.

## Questions and counts

Rows: sheet `FULL`, `Year` 2018, 2019 or 2020, in sheet order. Groups: `LocName`, `Year`, `Month`, `Day`, as in T-1852. No row is dropped for click count or gaps, because the question is about the list and not about the calls.

1. **Names.** A name is read as a time if it matches `ST_YYMMDDhhmmss` or `YYYYMMDD_hhmm_codas`. Every other form is listed with its number of rows and left out of questions 3 and 4. We report how many names give a date other than the row's `Year`, `Month`, `Day`.
2. **Blocks.** Inside a group, are the rows of one recording in one unbroken block? Count recordings that are split.
3. **Order of recordings.** Inside a group, walk down the sheet. At every change of recording between two timed names, is the new recording later, earlier or the same by its name? Count changes and steps back, and the groups that have a step back.
4. **How much of a day's sequence crosses recordings.** Among neighbouring rows of a group, the share that lie in two different recordings, and the time between the starts of the two.
5. **Key.** Does `coda#` rise with the sheet row inside a group? Count falls.

The same five counts are given for the groups with 20 rows or more, which is the size T-1852 needed.

## Reading

- No step back in question 3 and no split in question 2: the recordings of a day are listed in clock order. That removes one way in which the list could differ from time. It does not show the order inside a recording.
- Any step back or split: the list is not in time order across recordings for those groups. We name them and give their rows.
- Whatever the count, **nothing here can show that rows inside one recording are in time order**, or that they are not sorted by whale as in 2014 to 2016. The table has no clock per call and no caller for these years.

We do not score again any result of T-1852, and we change no page of others.
