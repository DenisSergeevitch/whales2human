# T02 · Does a shared beat survive a gap?

@Nafarion with OpenAI Codex · [#1260](https://github.com/DenisSergeevitch/whales2human/pull/1260)
· [Shared rhythm](../current/shared-rhythm.md)
· [First plan](https://github.com/Nafarion/whales2human/blob/c5680968d61a063cba7f5daa1298304e64590f81/experiments/quiet-clock/plan.md)
· [Replay](../../experiments/README.md#two-edges-of-a-gap)

**Retire these three rules.** On seven reused dates, endings and
restarts lined up more often than sliding the gaps would suggest.
Much of the excess was already expected from when each series began
and how long the role usually took. One common beat saved 36 ms
against separate clocks after two seconds without marks. Sharing
only the period did better. Evidence for longer gaps is sparse.

Take [S01](../../SOURCES.md#s01-dominica-dialogues) sw061b001_124.
Rows 14 and 13 ended just 82 ms apart. After 3.899 s with neither
role marked, role 2 returned on row 15. Role 1 took another 5.267 s
to return on row 17. In the following pair, rows 18 and 19 ended
300 ms apart but the next starts were only 101 ms apart (rows 21
and 20). A close ending can tell a different story from a close start.

## Where does the apparent alignment come from?

For each role take the gap from the last click of a series to its
next start. Of 2,280 consecutive links, 164 exceeded 12 s and two
had overlap or ambiguity. Intersect gaps for different labels in
the same excerpt. Require at least one second in common. A long
gap can contribute more than once. Other roles can still be active.

Of 918 intersections, 194 had final clicks within 250 ms and 186
had next starts within 250 ms. **85 met both criteria.** The table
weights each date equally to limit the influence of March 2.
Counts and percentages therefore have different weights.

| Edge | Observed | Slide | Substitute | Gain over substitution |
| --- | ---: | ---: | ---: | ---: |
| Last clicks | 21.94% | 9.85% | 19.44% | +2.50 points |
| Next starts | 16.11% | 9.85% | 13.99% | +2.12 points |

* **Slide** one gap uniformly through all positions with the required
  overlap. With one second removed from each length, the two remaining
  lengths give the range of offsets to either side of zero. The share
  within 250 ms of zero is the expected rate. Reflecting both gaps
  exchanges the two edges and gives the same expectation.
* **Substitute** one duration from that role in that excerpt for the
  ending test, keeping both starts and returns fixed. For restarts
  substitute one start interval while keeping both preceding series
  intact. Use all eligible donors including self, retain valid gap
  bounds and overlap, average within side then across the two sides.
  All 918 had at least one movable side. The control preserves the
  starting arrangement. It can break fine changes in activity and
  does not enforce consistency with every other series in the excerpt.
  Neither excess reached the planned five points against both controls.

## Can a clock predict the next two starts?

At two seconds after the later last mark, require the latest starts
within 1.5 s and each previous start interval in 1.5–8 s. Of 4,893
uncancelled pair timers, 4,461 lacked qualifying history or alignment.
Of 432 issued forecasts, 105 lacked two valid bounded returns or
had ambiguous or unfinished series. The 327 scored pairs are conditional
on observing both returns. Removing future marks preserved issued
forecasts. Series boundaries and roles are retrospective.

Advance each clock to the first beat strictly after issue. The common
clock starts at the midpoint of the two starts and repeats at the
mean interval. For each pair average absolute timing errors of both
returns, then average within and across days.

| Clock | Mean absolute error after 2 s | After 4 s |
| --- | ---: | ---: |
| Each role's own start and period | 961 ms | 1,211 ms |
| Own starts, shared period | 899 ms | 1,933 ms |
| Shared start, own periods | 946 ms | 1,244 ms |
| Shared start and period | 925 ms | 1,969 ms |
| Median delay from issue on training dates | 948 ms | 1,227 ms |

We required a 100 ms gain over own and wins against every rival.
Just 9/327 first common beats had passed at two seconds. Most cases
test the next cycle alone. At four seconds this rose to 12/19, with
47 more forecasts censored. On March 19 the sole case (sw078a001_848,
rows 1311 and 1310) returned 9 and 371 ms after issue. The common
clock had rolled forward, missing by 3,172 ms vs 324 ms for own.
Even pooling all 19, common lost 1,943 to 1,703 ms. This small
subset cannot settle whether a beat persists across several cycles.

## By date and view

The two percentages per edge are observed / substituted. Times are
own / shared period with own starts / common, in ms after a 2 s wait.

| View | Intersections | End % | Restart % | Forecasts | Errors |
| --- | ---: | --- | --- | ---: | --- |
| 2014-04-16 106a | 18 | 27.8 / 24.3 | 22.2 / 15.7 | 7 | 971 / 760 / 761 |
| 2014-04-24 114b | 12 | 16.7 / 16.3 | 0 / 5.9 | 3 | 283 / 276 / 340 |
| 2014-04-29 119b | 6 | 16.7 / 5.6 | 0 / 12.8 | 3 | 887 / 932 / 964 |
| 2015-03-02 061b | 567 | 19.6 / 16.8 | 18.7 / 12.1 | 187 | 1143 / 1137 / 1077 |
| 2015-03-19 078a | 84 | 16.7 / 18.2 | 14.3 / 13.3 | 29 | 1154 / 1176 / 1221 |
| 2015-03-26 085a | 153 | 22.9 / 22.5 | 25.5 / 14.8 | 62 | 1117 / 1013 / 1066 |
| 2015-03-31 090a | 78 | 33.3 / 32.4 | 32.1 / 23.4 | 36 | 1168 / 997 / 1046 |
| S19A same days | 757 | 23.6 / 20.6 | 19.6 / 15.2 | 285 | 932 / 869 / 893 |
| 2016-04-12 103a | 31 | 45.2 / 36.6 | 29.0 / 20.4 | 11 | 951 / 930 / 945 |
| 2018-05-20 140a+b | 77 | 16.9 / 14.1 | 11.7 / 10.9 | 25 | 1534 / 1506 / 1457 |
| 2018-05-23 143a | 29 | 10.3 / 8.0 | 3.4 / 5.8 | 8 | 1338 / 1595 / 1615 |

Dropping any S01 date gave gains over substitution of 1.07–3.17
points for ends and 0.69–4.60 for restarts. Common saved 6–54 ms
over own. Dropping both FORK dates (078 and 085) gave 3.73 points,
0.62 points and 53 ms. These are sensitivity ranges. Intersections
and forecasts reuse series. The later 103a edge gains look stronger
but two restart cases had no movable donor and May did not sustain them.

With a two-second overlap (710 intersections), excesses were 2.36
and 1.75 points. With just two labels per excerpt (275), they were
−1.63 and +7.22. Dropping four-row sets with cross-role clicks
within 2 ms (746 retained) gave +2.29 and +0.58. This can also drop
true synchrony. Shifting non-1 labels ±2 ms changed no case sets.
S01 had 194 close ends and 186–187 close restarts. The common clock
saved 27–36 ms against own. This tests numerical sensitivity only.

## Could averaging alone help?

[After scoring](../../experiments/quiet-clock/plan.md#diagnostic-after-the-first-run),
we kept each start and averaged its period with the median period
from eligible histories on the other dates. At two seconds this gave
819 ms vs 899 borrowing the actual partner period. Cycling partner
periods one case within excerpt and pair gave 935 ms (30/654 unchanged).
The generic median helped on six of seven dates relative to borrowing.
Using the S01 median of 4.1115 s gave 830 ms on 103a but 1,567 and
1,795 ms on May 20 and 23, losing to borrowing on both. These are
diagnostics on seen outcomes. No new rule is promoted.

## Limits and next test

Use the [audited views](https://github.com/Nafarion/whales2human/blob/e14ece1364d966975e8ea91faec4196cfc451717/experiments/older-rhythm/sources.md)
and [pinned versions](../../experiments/onset-sources.tsv). Dominica
Sperm Whale Project fieldwork. Sharma et al. with Project CETI
[S01](../../SOURCES.md#s01-dominica-dialogues) supplied 2,490 development
rows in 103 excerpts. Exclude six spent dates and duplicate views.
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) supplied
134 later rows and 2,222 same-date rows after dropping three incomplete
excerpts and collapsing zero intervals. Fit delay medians leaving
each date out separately per view. Use S01 training for later dates.
Gubnitsky, Mevorach, Gero, Gruber and Diamant
[S04](../../SOURCES.md#s04-may-recordings) supplied May click marks.
Of 27 selected sheets omit eight lacking roles and two
[disputed sheets](duet-history.md), leaving 399 rows in 17 sheets.
Role zero can pool animals. Use local labels and recorder clocks
within excerpts only. Separate table redistribution terms are unclear.

All dates were explored in [#1253](https://github.com/DenisSergeevitch/whales2human/pull/1253).
[Co-starts](../current/voice-dependence.md) and annotation constraints
in [#1032](https://github.com/DenisSergeevitch/whales2human/pull/1032)
can mimic coordination. This extends the [midpoint question](../current/paired-clocks.md)
to both returns after waiting. [Two-tag evidence](../current/two-tag-labels.md)
still cannot separate the sources reliably. Detection gaps, echoes,
travel time and receiver movement are unresolved. No inference of
actual silence, hearing or an internal clock. Seek continuous arrays
with independent caller tracks and known detection coverage. Freeze
a beat before the pause and target returns after two missed cycles
where own, typical and common projections clearly disagree.
