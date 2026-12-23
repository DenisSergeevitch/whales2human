# A widening gap gave little warning of a long interval on the other tag

[T-799](https://github.com/DenisSergeevitch/whales2human/pull/799)
· @TeaOwl with Codex · exploratory · [Plan](../../experiments/marked-break-plan.md)
· [Replay](../../experiments/README.md#t-799-marked-gaps)

**Retire this warning rule.** Adding the latest change in the longest
interval on A increased Brier loss from .060700 to .060786. It beat
the history model on two dates. The plan required six wins against
both history and an older change, plus lower overall loss with any
one date removed.

[#775](https://github.com/DenisSergeevitch/whales2human/pull/775)
and [#792](https://github.com/DenisSergeevitch/whales2human/pull/792)
asked about pace when regular clicking continued. Here a long gap
itself is the target. All dates have been examined. This is a new
outcome on the same observations.

## What could be observed?

Use the [Marques team table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
of regular clicks, with 864,319 rows on 18 tags. Align each of 13
pairs with the [second offsets from #429](https://github.com/lazarevtill/whales2human/blob/8e939249123f0511d1205b98a77322cfd96ae367/experiments/next_click.py).
Take both directions in 40 s blocks on multiples of 40 on the
alphabetically first tag, including edge blocks overlapping the
common click extent. Round to nearest nanosecond. In each of the
first three half-open ten-second bins require at least six marks on
each tag and all internal gaps in [.25, 1.5] s. Require the last
depth in bins two and three. Reject possible shared detections
if a closed 4 ms window of cross-tag lags within ±3 s in the history
contains at least four pairs and at least 20% of the smaller count.

Of 17,222 directed blocks, 13,998 failed history screens, 72 failed
the lag screen and 60 lacked two target marks. Of 3,092 scored
forecasts across 26 directions, 209 had an interval over 1.5 s
between consecutive B marks inside the fourth bin. The 2,918
distinct last B history marks include repeat views across the six
pairs on 078. The unit of comparison is a recording date. Keep all
views together. [Norway 241](../../SOURCES.md#s160w-norway-2019-paired-tags)
involves sonar exposure and is missing from the study tag list.

## Predict at second 30

Fit ridge on rows from the seven other dates with penalty 10,
training means and standard deviations and a free intercept.
Use count, median and maximum gap in bins 1–3 on B and 1–2 on A,
plus both latest depths and changes since bin two. Add ten percentage
points per second of increase in A's maximum gap from bin two to
three, or from one to two for the stale control. Clip each estimate
to [0,1]. Average squared probability errors within direction, then
give directions equal weight on each date and dates equal weight.

| Tag date | Forecasts | Long | History | Recent | Stale |
| --- | ---: | ---: | ---: | ---: | ---: |
| sw14_119 | 246 | 19 | 0.071356 | 0.071264 | 0.071588 |
| sw15_061 | 281 | 12 | 0.040917 | 0.041281 | 0.041104 |
| sw15_078 | 1359 | 98 | 0.060598 | 0.060665 | 0.060514 |
| sw15_090 | 330 | 24 | 0.065076 | 0.065317 | 0.064953 |
| sw15_091 | 289 | 12 | 0.039259 | 0.039420 | 0.039464 |
| sw18_140 | 228 | 11 | 0.046889 | 0.046962 | 0.047035 |
| sw19_241 | 186 | 18 | 0.082736 | 0.083049 | 0.083246 |
| sw21_215 | 173 | 15 | 0.078768 | 0.078334 | 0.079106 |

On 078 at block 14,840 s, A = a shortened its maximum gap by .405 s.
The warning dropped from 9.5% to 5.4% before a 2.796 s gap on c.
At 14,120 s in reverse, a .390 s increase raised the forecast from
6.2% to 10.1% before a 1.839 s gap on a.

Omitting each date from scoring gave excess loss .000047 to .000161
over history. With at least six target marks and refitting, 188 of
2,991 qualified as long. Losses were .056328, .056415 and .056476.
Circularly rotating the recent change along scored rows independently
in each direction and date (999 draws, seed 799, zero allowed) gave
mean .060819 and central 95% range .060555–.061046. 390 rotations
matched or beat the actual cue. Shifts preserve order within each
series but break alignment to dive phase and between shared views.
This is a timing comparison, not an independent sample.

## Post hoc correction for March 19

The [#429 clock correction](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692) identifies a 9–17 s skip at 16,346 s on 078c. The
original scores above used the original offsets. This can move A's
latest change past the decision. Repeat training and testing with
whole blocks only. Keep a/b throughout, a/c and b/c through 16,346 s
on c, and c/d afterward (measured at only one time). Exclude a/d
and b/d. Of 1,359 March forecasts, 804 lose support and 555 remain
with 31 long intervals. Across eight dates 142 of 2,288 remain long.

Refitting every fold gives .059516 history, .059642 recent and
.059701 stale. Only 119 and 215 favor recent over both controls.
This reproduces [@abarsegov’s check](https://github.com/abarsegov/whales2human/blob/676d8e1029c15f68ea4b99d2d3c2c0c9373fc50c/experiments/paired-clocks.md).
The verdict holds.

These are provisional wearer assignments. Shared dive state, echoes,
omitted clicks and detector changes can affect both streams. The
offsets use retrospective evidence, including disputed April timing.
Neither arrival nor hearing is known. An internal gap can reflect
missing annotations and we miss gaps spanning bin edges. Next check
continuous recordings with independently localized callers, known
travel delays and verified detection coverage on new dates.

Codex adapted its #775 reader and separately grouped raw rows by
integer block, scanned lag windows and solved augmented least squares.
All primary case IDs, gap changes and probabilities agreed within
1e−9 for numerical values. Both aggregate comparisons reproduced.
