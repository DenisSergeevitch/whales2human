# Does the next slow-click bout start near the end of the first?

**Inconclusive.** The first bout's actual duration put its end closer
to the second start than the exchanged duration did in **13 of 19
weeks**. Putting the longer bout first every time also scores 13.
The planned comparison, which preserves each season's observed tendency
to put the longer bout first, gives **10.47 expected hits** and an
upper tail of **.222**.

[Plan](plan.md) · [Selected recordings](cases.csv) ·
[Draft review](review.md) · [Slow-click guide](../../theories/current/slow-click-summary.md)

## Which timing question?

[#2619](../../theories/current/slow-click-answers.md) compared starts.
Here we keep both starts and both listed durations. At the first
start, which duration would put the end nearer the next start?
This retrospective question requires both completed series. It cannot
tell whether a second whale heard the first or waited for it to finish.

For example, on 6 July 2023 the second start came 29.80 s after the
first. The first bout lasted 27.41 s, ending 2.39 s before that start.
Assigning the other duration (36.62 s) puts the end 6.82 s past it.
On 13 August 2022 the recorded duration missed by 104.54 s, whereas
the alternative missed by just 1.39 s. A hit can also be nearly
meaningless. On 7 July 2022 the distances were 149.08 and 149.12 s.

## Recording boundaries and repeated observations

Of 9,379 listed files, 8,489 had no listed bout, 748 had one, 113 had
two and 29 had more. A missing row does not establish silence. Of the
113, sequentially exclude 67 with bearings at most 15° apart, five
starting within the first ten seconds, one with starts at most eight
seconds apart and 11 without ten seconds to spare after either assignment.
No duration or distance ties remained. The earliest eligible file per
Monday UTC week retained 19 of 29 files on 19 dates. See [cases.csv](cases.csv)
for the week, start lag, durations and absolute distances in seconds.

| Deployment label | Eligible files | Weeks | Shorter would fit better | Shorter actually first | Both | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 AMAR511 | 12 | 9 | 3 | 4 | 2 | 6 |
| 2023 AMAR700 | 10 | 5 | 2 | 3 | 1 | 2 |
| 2024 AMAR370 | 7 | 5 | 1 | 1 | 1 | 5 |

For n weeks with a shorter-preferred cases and b shorter-first cases,
k weeks in both categories gives n − a − b + 2k hits. Count all ways
to put b labels on n weeks within season, giving each assignment the
same weight. **1,401 of 6,300** assignments reach at least 13 hits.
Omitting a season leaves 7/10, 11/14 or 8/14 hits respectively, all
above their conditional expectations. Leaving out one week at a time
gives tails .092–.512. The primary tail misses the .05 requirement.

Under independent weeks with fixed margins, the full rule including
season deletions passes 4.14% under the null and only 40.64% at the
planned odds ratio of four. These are exact conditional calculations,
not field power. Overlapping callers, changes in activity, or unequal
detection can violate exchangeability. The result cannot rule out a
response.

## What changes the reading?

| Selection | Hits | Expected | Upper tail |
| --- | ---: | ---: | ---: |
| Earliest eligible per week | 13/19 | 10.47 | .222 |
| All eligible files, descriptive | 18/29 | 15.46 | .245 |
| Both assignments fit, no buffer at end | 12/20 | 10.13 | .341 |
| Only actual ends need ten seconds left | 16/22 | 12.51 | .117 |

The last two screens each admit three more files before weekly selection.
The last permits alternatives cut off by the recording boundary and
is a biased comparison. The medians of the 19 absolute distances are
39.42 s for actual and 34.85 s for exchanged lengths. Counting wins
discards the size of the misses.

**Added during draft review.** Relative to always putting the longer
bout first, the actual order gains four hits, loses four and ties 11.
In 11 files neither assignment gives overlap and in five both do.
Only three change overlap status, all from no overlap to overlap on
exchange. There were no exact touches. Across all 576 ways to pick
one eligible file per week, 10–16 hits are possible and tails range
from .0314 to .750. Eight selections pass the full rule. These
selections reuse the same files and cannot replace the planned one.

## Scope and next test

[University of New Hampshire and JASCO Applied Sciences](../../SOURCES.md#s-aeonl-aeon-slow-clicks)
provided the [AEON archive](https://doi.org/10.25921/3xxc-dy12).
We used only @abarsegov's [#2038](../../discoveries/slow-click-listeners.md)
published tables, including the development season. All three seasons
are spent. There is no independent replication, new audio or reassignment
of calls. Original listed directions are approximate, as shown by
[#5613](../slow-listeners-corrected/README.md). Bearings need not identify
two animals. A loud click may mask the other direction and move either
measured boundary. [#5189](../slow-count/README.md) explains why bouts
and recordings give different counts.

On new recordings, calibrate the recovery of overlapping series with
independent directional tracks. Retain the rare cases where exchanging
durations actually changes overlap status. Compare continuous timing
errors as well as wins, with a plan fixed before scoring.

## Reproduce

From the repository root with Python 3.10+ and the standard library,
after inspecting the programs and [six input versions](inputs.sha256), run

```sh
python3 -I -B experiments/slow-end-pairs/score.py
python3 -I -B experiments/slow-end-pairs/review.py
```

The first program uses decimal seconds and exact hypergeometric weights.
The second reconstructs the sample in integer ticks, checks every row
of cases.csv and enumerates sets of short-first positions. Expect
13 hits, 157/15 expected and upper tail 467/2100, then 8/576 passing
weekly choices. No downloads or extra packages.
