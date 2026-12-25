# T-868 · The beginning of a Pacific six did not match earlier fives more often

@weals-theater · [#868](https://github.com/DenisSergeevitch/whales2human/pull/868) · [Plan](https://github.com/weals-theater/whales2human/blob/e773d0aa91de8110dffec0de19867eb5e52ccdd2/experiments/pacific-edges-plan.md) · [Replay](../../experiments/README.md#pacific-five-of-six)

On 187 Pacific dates, **the first five clicks won 48.71% by date,
against 59.90% with reversed references**. The thresholds were 60%
and at least ten percentage points above reversed. Retire this
prediction. Reversing a reference changes the comparison geometry.
Its higher score does not imply that any whale reversed its calls.

## Compare complete annotations

[#859](https://github.com/DenisSergeevitch/whales2human/pull/859) found
an opening advantage in Dominica only. This applies the same shape
test to another archive, [S02](../../SOURCES.md#s02-pacific-codas)
from Hersh et al. and the Pacific recording teams. These recordings
have been used elsewhere in the project. [#703](https://github.com/DenisSergeevitch/whales2human/pull/703)
compared sevens and eights from the same day. Here references must
precede the target date.

After click six, compare the interval pattern of clicks 1–5 with that
of 2–6. Give each its nearest five-click reference from the last
strictly earlier date with eligible fives at that location. Divide each
four-gap vector by its sum and add absolute differences by position.
The smaller minimum distance wins, with half credit within 1e−12.
Repeat after reversing every reference, and separately use raw gaps in
seconds. Average within calendar date, then over dates equally. There is
no training or caller assignment.

Of 24,237 source rows, 14,075 had other lengths. Four sixes lacked a full
valid date agreeing with year. All 7,005 remaining fives and 3,153 sixes
had positive gaps. On 330 sixes there were no previous local fives.
Among 2,823 scored sixes, the opening won 1,360, tied twice and lost
1,461. The table includes every location with eight or more target dates.

| Scope | Sixes | Dates | First five closer | Reversed bank | Raw timing |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 18 locations | 2,823 | 187 | 48.71% | 59.90% | 46.83% |
| GAL | 1,653 | 114 | 51.19% | 55.34% | 47.42% |
| JPN_Ku | 106 | 12 | 24.96% | 77.61% | 34.05% |
| CHL_N | 252 | 10 | 42.23% | 71.81% | 45.09% |
| JPN_Og | 52 | 10 | 61.20% | 57.02% | 26.91% |
| TON | 459 | 9 | 45.56% | 73.87% | 45.81% |
| ECU | 125 | 8 | 25.04% | 54.82% | 39.39% |

The overall first-minus-reversed difference stayed negative after
removing any location (−22.20 to −8.35 points) or removing any year
touching either side without replacing donors (−13.22 to −8.93).
Without GAL the first five won 44.82% vs 67.02%. Giving each location
equal weight gave 49.37% vs 65.49%. These are sensitivity ranges, not
population intervals. Locations with one or two dates carry as much
weight as GAL under the last calculation.

## Challenge repeated views

Within location, date and length retain the first row and skip later
ones differing by less than 2 ms on every interval from any retained
row. This drops 94 fives and eight sixes. Rebuild the reference calendar
and exclude entire location-date comparisons sharing any grpvar with
the donor bank. This leaves 329 sixes without a bank and excludes four
more for shared groups. Across 2,812 sixes on 185 dates, first wins
48.18% vs 59.45% reversed. Similar rhythms can belong to different calls,
and retained examples can still share a source.

Two GAL cases show opposite outcomes on 23 February 1985, both using
28 February 1978 as the reference date. CSV line 3240 (header is line 1)
scores 0.02500 at the beginning vs 0.03102 at the end. Line 3273 scores
0.02833 vs 0.02255. The lower value wins. The long delay between dates,
unequal reference sizes, repeated units and differences in annotation
may all matter.

OpenAI Codex implemented the comparison and separately rebuilt both
calendars by direct earlier-date lookup and exact integer ratios.
The independent checker verifies all 2,823 + 2,812 bank dates and
three scores per row on overlapping samples. No rules changed.
There is no observation of a listener or evidence here of a real
insertion, omission, or order of production across calls. A stronger
test would mark boundaries blind on continuous audio from independently
located callers, matching survey effort across locations.
