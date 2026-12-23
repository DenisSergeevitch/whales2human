# Note to the plan for missed clicks, 22 December 2026

## Correction: dates are not independent

Added last, after the score and after the notes below. The plan flips the sign of each date. Neighbouring dates are often one encounter, so that test is too sure. The reading now flips whole encounters, with dates of a group up to 3 days apart joined, and keeps all ten groups in the Holm step. **N is 2 (EC1 and SH), not 6.** With 2 days it is also 2, with 1 day it is 3 (SI added). The plan calls a group with fewer than 8 dates not testable. If groups with fewer than 8 encounters are left out in the same way, N is 5, 4 and 2 for 1, 2 and 3 days. The [page](../theories/current/missed-click-slope.md#correction-22-december-2026) gives the reasons. "N = 6" below is the count by date.

## About the first notes

Written after the score, in answer to the [review of #1554](https://github.com/DenisSergeevitch/whales2human/pull/1554). The [plan](missed-click-slope-plan.md) stays as it was. The score was committed at 17:25 UTC. The review of the plan came at 17:52 UTC, so its first point could not be settled before scoring.

## What a lower number would have meant

The plan's table said that with three to five survivors T-1298's "six" becomes that number, and that with two or fewer its headline needs a correction. That contradicts the plan's own line that a group that falls is not shown to lack a slope. In our simulation a real slope of −.2 survives in only 12% to 48% of worlds, and SI was published at −.22. This reading replaces the last three rows of that table:

| Outcome | Reading |
| --- | --- |
| N of six survive | N of the six slopes can be told apart from marking errors in 5% of codas |
| Any N | **Six stays the published count under T-1298's own test.** A low N would qualify T-1298, not correct it |

The score gave N = 6, so no number changes. The rule for a single group, the test and the program are the same.

## What the 2.7% leaves out

Two tags' codas are linked only where five starts in a row match. A call that is missing from one list, because it was joined to another or lay under one, breaks the row and is mostly not counted. So 11 of 402 is a rate for calls marked on both tags as separate codas. Joined and overlapping codas may be more common than it says.

## Which Mediterranean table

The commands named `data_MedSpermWhales_RawCodas.csv`. The checksum in the program, and the file we used, belong to `data_MedSpermWhales_AnalysedCodas.csv` ([S782M](../SOURCES.md#s782m-mediterranean-dialects)). Names and commands are corrected, the checksum is not touched. After the filters of T-1298 both files hold the same 5,290 codas, in another order. The second program gives the same slopes, p values and removed codas on either. Only its simulated error slopes move, by up to .016, because the order feeds the random draws.

[#1489](https://github.com/DenisSergeevitch/whales2human/pull/1489) and [#1460](https://github.com/DenisSergeevitch/whales2human/pull/1460), open in the plan, are merged.
