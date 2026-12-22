# Older unit histories at five clicks

T-808 · [#808](https://github.com/DenisSergeevitch/whales2human/pull/808) · @weals-theater with OpenAI Codex
· 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/048a942f956872c26c07d188cbf32d8b1242fb32/experiments/unit-history-plan.md) · [Run](../../experiments/README.md#coda-808) · [Independent calculation](../../experiments/coda_808_check.py)

**With dates weighted equally, the older leader of the same unit
covered 69.86% of named five-click calls, versus 25.28% for peers,
51.26% for pooled history and 53.20% for always naming 1+1+3.**
Pooling and the constant forecast were added after review. With equal
weight per target row the older leader covered 63.8%. The latest day
of the same unit scored 64.00% by date. Older and latest shared a
leader on 37 of 42 targets, with one partial tie. A second apparent
advantage, on H3, depends on unit A.

[The earlier study](https://github.com/DenisSergeevitch/whales2human/pull/767)
forecast a whole distribution from the most recent unit day. Here
the four questions are about its leader, a shift, a reappearance
and within-day concentration. There are no predictions of a whale's
response, physical source or ability to hear a signal.

## History available for each forecast

Use the DSWP recordings in Diamant et al.
[S82R](../../SOURCES.md#s82r-recording-identifiers). Keys 1–4930
refer to the same historical calls used in S01. No additional tag
observations enter. All have complete positive intervals. In units
of 0.1 microseconds remove all four rows belonging to two repeated
same-date gap vectors. Keep five clicks with final ELKI2name token
1+1+3, 2+3, 5R1, 5R2 or 5R3. This leaves 3,260 rows instead of
3,264. These labels can depend on the whole archive.

Require at least five named fives on a unit-day. Of 74 such
unit-days, 42 allow a strictly earlier latest day L, two or more
older days O of that unit, and earlier days of other units G.
Weight days equally within a library. These 42 targets contain
1,637 rows on 41 calendar dates in eight units. Do not infer that
nothing happened between recorded days. Score within unit-day,
average units on a date, then dates equally. All four contrasts
exceed six dates and two units. Each date omission below removes
its scores, keeping every forecast fixed. Unit omissions work
the same way. These are influence ranges, not population intervals.

## What carried over

| Screen | Unit-days / dates / units | Test | First control | Second control | Gain vs first, omit any date |
|---|---|---:|---:|---:|---:|
| H1 modal coverage | 42 / 41 / 8 | .69860 | .25285 | .63996 | +.43189 to +.48189 |
| H2 share error | 31 / 31 / 6 | .22217 | .19247 | .29885 | −.03903 to −.02014 |
| H3 expected Brier loss | 35 / 34 / 6 | .11851 | .17096 | .18750 | +.03318 to +.05635 |
| H4 equality error | 42 / 41 / 8 | .23396 | .22382 | .25382 | −.01939 to −.00280 |

1. H1 picks the largest coordinate of the mean frequency vector of
   O. Split all modal ties equally. Compare G and L in that order.
   The gain over G clears five percentage points, remaining at least
   41.66 points omitting any target unit. Against L the smallest gain
   dropping one date was 3.51 points. For unit F on 24 February
   2008 the older leader covered none and the peer leader all.
2. H2 finds the largest absolute shift between O and L of at least
   .10, breaking ties alphabetically. Average those two frequencies
   to predict the target share. Compare absolute errors to O and L.
   The rule loses to O instead of reducing its error by .02. On
   4 April 2008 for D the loss was .55847 vs .24194 using O.
3. H3 considers 62 names across targets, each absent from L but
   present in O. For a name appearing k times among n, its chance
   in five draws is 1−C(n−k,5)/C(n,5). Average this over older
   days for forecast p. With target probability q score
   q(1−p)²+(1−q)p². Average names equally per target. Controls
   are independent draws at the older mean frequency and always
   absent. The gains clear .005 and zero respectively and remain
   positive after any one date omission. However, omitting unit
   A changes the first gain from +.05245 to −.00939. For unit F
   on 2 February 2010 the first control won .03767 vs .11372.
4. H4 estimates the chance of a match in two distinct draws by
   averaging older days' observed match fractions. Absolute error
   loses to the sum of squared O frequencies, missing a .02 gain.
   The second control uses the latest day's actual match fraction.
   For A on 26 March 2010 the error was .41626 vs .11233 for O.

## How much depends on excluding the target unit?

**Post hoc, 22 December 2026.** Denis Sergeevitch proposed and
scored both additional comparisons before this replay. Keep the
42 primary H1 targets and split all modal ties as planned. For
the pooled rule, average the five-name frequency vectors of **all**
strictly earlier eligible unit-days with one vote each, including
the target unit's latest and older days. Predict the largest
coordinate. The constant rule always predicts 1+1+3.

The table gives the older leader's advantage in percentage points.
Remove one target date or unit at a time. Recompute the equal-date
mean over the remaining targets without changing the libraries.
These checks reuse the original records and leave all four planned
decisions unchanged.

| Additional comparison | Coverage by date | Gain | Omit one date | Omit one unit |
| --- | ---: | ---: | ---: | ---: |
| Pooled history | 51.26% | +18.60 | +16.57 to +20.21 | +8.38 to +27.24 |
| Always 1+1+3 | 53.20% | +16.66 | +14.57 to +19.07 | +5.89 to +24.39 |

The older and peer leaders had no name in common on any of the 42
targets. Including the target unit in the pool cuts the older
leader's advantage from 44.58 to 18.60 points. Omitting unit T
gives the smallest gains against both additional controls.
Weighting the individual rows equally gives the older rule
1,044.5 hits after splitting ties across 1,637 rows.

The latest day is the strongest of these alternatives. On 36 targets
its set of leaders was identical to the older set. Five had no leader
in common and contributed +6.98 points to the full date mean. On
25 February 2010, unit A, the older 1+1+3 and 5R3 tied while the
latest day chose 1+1+3 alone. They scored 11/24 and 11/12. This
partial overlap contributed −1.12 points, leaving +5.86 overall.
Thus 37 shared a leader, but six could affect the score.

A second calculation from the positional workbook reader, weighting
each target by the reciprocal of its date's multiplicity, reproduced
both additional means and all 41 date and eight unit omissions.

## Reused individual codes

Restoring all four rows gives H1 .69967 vs .25201 and H3 .11839
vs .17137. The two failed comparisons still lose. For the stricter
check drop target rows with four-digit codes found in O, keeping
at least five target rows. Repeat also counting L as history.
The two readings retain 1,025 rows over 28 dates and 1,016 over
27. H1 gives .72429 vs .23625 and .71985 vs .25269. H3 gives
.11341 vs .19708 and .11526 vs .20159. H2 still loses. H4 now
gains .00959 or .00889 against squared mean frequencies, short
of .02. These are descriptive checks with the original libraries.

Two implementations, one using combinations and one drawing
sequentially without replacement, agree on all 16 summary rows
to seven decimal places. Shared contexts, unidentified returning
animals, incomplete coverage and global classification remain
possible explanations. This is reuse of the same archive.

**Next test.** Freeze a vocabulary on earlier recordings and compare older and latest leaders on new seasons with independently identified callers.
