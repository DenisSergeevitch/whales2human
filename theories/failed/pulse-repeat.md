# T-192 - Does a change in pulse spacing last through a call?

**Only 60 of 127 measurable warnings repeated.** The difference carried
information about those particular calls. It failed the planned test
for expecting a repeat most of the time across dates. Use such warnings
to select recordings to inspect. They cannot justify changing a caller
label on their own.

## Two ways a warning can turn out

A coda is a short series of clicks. Within a click, pulses can arrive a
few milliseconds apart. In [#176](https://github.com/DenisSergeevitch/whales2human/pull/176)
two summaries of pulse spacing (IPI) shared some of the same measurements.
We asked whether a difference between two calls would survive when the
check shared **none** of the numbered measurements used for the warning.

Take two calls assigned the same local role A, with one other role B
between them. For each A average IPI fields 1 and 2. Subtract the earlier
average from the later one. If the difference exceeds 0.10 ms in either
direction, predict another difference over 0.10 ms in that direction
using only fields 3 and 4.

- [S01](../../SOURCES.md#s01-dominica-dialogues) rows 211 and 213
  fell by 0.4292 ms on the first comparison and by 0.4583 ms on the second.
- Rows 219 and 221 in the **same recording** rose by 0.4917 ms and then
  fell by 1.3375 ms. Both pairs had raised concerns in #176. A full-call
  median hides the reversal.

Rows count from one after the header. Pulse values come from
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
The [plan](../../experiments/pulse-repeat-plan.md) fixed the threshold
and decision before scoring. This is a retrospective measurement audit
on reused dates. It makes no forecast about B and changes no decision
in [#24](https://github.com/DenisSergeevitch/whales2human/pull/24).

## How often did it repeat?

Use one recorder per development date, excluding all six later F04 dates.
Count every eligible A-B-A within 16 seconds in the same REC, regardless
of what follows. The warning uses information through the measurement
of the second click of the returning A, assuming the numbered fields
preserve click order. Only the outcome check requires four clicks.
See the [replay](../../experiments/README.md#pulse-repeat) for the joins.

| Date | A-B-A | Warnings | Hits / scored | Opposite | Close | Between | Hits / comparable | Substitute rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 30 | 7 | 2/7 | 1 | 2 | 2 | 2/6 | 8.33% |
| 2014-04-24 | 0 | 0 | - | - | - | - | - | - |
| 2014-04-29 | 11 | 1 | 1/1 | 0 | 0 | 0 | 1/1 | 0% |
| 2015-03-02 | 448 | 48 | 20/40 | 11 | 6 | 3 | 18/38 | 23.15% |
| 2015-03-19 | 58 | 14 | 7/14 | 4 | 2 | 1 | 5/12 | 27.76% |
| 2015-03-26 | 189 | 35 | 19/34 | 2 | 6 | 7 | 19/32 | 27.07% |
| 2015-03-31 | 115 | 31 | 11/31 | 4 | 13 | 3 | 9/26 | 24.14% |
| **Total** | **851** | **136** | **60/127** | **22** | **29** | **16** | **54/115** | - |

Opposite means over 0.10 ms in the wrong direction. Close means at most
0.05 ms apart. Between includes 0.10 ms. Seven warnings lacked four
clicks and two lacked usable later IPIs. Counting all nine as misses
or hits puts pooled precision between 60/136 and 69/136 (44.12% to
50.74%). Missing annotations cannot establish silence.

**Majority prediction failed.** The 127 scored warnings involve just
216 distinct A calls in 35 REC labels over six dates. Each contributes
four IPI fields per distinct call. Repeated calls and REC labels do
not establish independent encounters. Weighting each date equally gave
53.32%, above the 50% needed to beat always predicting no repeat on
the warnings. Omitting April 29 with its single success gave 43.99%.
We required a majority after every date deletion and at least 20
warnings across three dates. Ranges measure sensitivity to dates.

| Planned checks | Hits / scored | Equal-date rate | Drop one date |
| --- | ---: | ---: | ---: |
| All | 60/127 | 53.32% | 43.99% to 58.27% |
| Never reuse a call in any position | 29/57 | 47.58% | 42.29% to 55.31% |
| First two IPIs within 0.30 ms in each call | 23/45 | 51.76% | 42.11% to 62.11% |
| Separated calls and strict annotations | 21/34 | 61.81% | 54.17% to 67.50% |

The last row is the strongest challenge. A [pre-score addition](https://github.com/Doma-Sapiens/whales2human/commit/f1c7715b5d9c1b4289b4ae0ce9b1f53a4002fdcc)
followed a structural check. In 12 of 2,413 S19A rows an in-range
IPI occurred beyond the stated click count. One scored warning touched
such a row. Require matching counts, every gap equal, exactly the
expected IPI slots in range and all three calls separate in time.
A majority survives here, but this excludes 93 warnings and uses the
ends of calls. It cannot fix the original rule at click two. The
no-reuse check keeps the earliest available scorable triple, even
without a warning, then skips triples sharing any of its calls.

## Does the specific pair matter?

Substitute the later measurement difference from another scorable
pair in the same REC with the same local A and no A endpoint in common.
Use all such pairs, including unflagged ones. Average over substitutes
per warning, then warnings per date, then dates. Twelve warnings
lacked substitutes. On the same 115 warnings, real pairs scored
**52.73% against 18.41%**. The advantage remained 21.18 to 39.09
percentage points after omitting any one date. This comparison preserves
recording and role but can change local activity and measurement quality.

That gap could reflect the size of the change alone. In a
[post hoc check](../../experiments/pulse-repeat-control.md), require both
the real and substitute outcomes to exceed 0.10 ms in magnitude.
Direction agreed in 44/65 real pairs on five dates, 71.15% vs 40.21%
with equal date weights. The advantage ranged from 13.67 to 40.91 points
after date deletions. March 19 went the other way (3/7 vs 51.81%).
This conditions on the outcome and cannot identify useful warnings in advance.

## What remains of the 27 concerns in #176?

Rebuilding its 144 windows and 75 full matches gives the same 27
distinct disagreements. Of those, one lacked usable opening IPIs,
five raised no opening warning and four warnings were too short to
check. **13 of the 17 checkable warnings repeated**, three reversed
(rows 96/98, 219/221 and 1337/1339) and one fell between thresholds
(413/415). The much-discussed 62/64 pair had only three clicks per
call. These 27 were selected using whole calls, including the fields
tested here. They cannot independently validate the warning.

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) describe
using IPI alongside other cues for wearer attribution and deduplication
in their [methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/).
S19A field order has no explicit guarantee we could find. Even
consistent spacing can reflect sound paths, echoes or shared marking
errors. Different receivers can disagree as in
[#81](https://github.com/DenisSergeevitch/whales2human/pull/81) and
[#85](https://github.com/DenisSergeevitch/whales2human/pull/85).
Neither identity, hearing nor intent follows. On new dates localize
callers independently, mark the same clicks blind on two receivers,
then test how often these warnings distinguish known repeats from
known changes of caller.

[PR #192](https://github.com/DenisSergeevitch/whales2human/pull/192) -
[Shared rhythm](../current/shared-rhythm.md) -
[Code](../../experiments/pulse_repeat.py)
