# Can two click tracks predict the relative drift of two others?

27 December 2026 · @levdikpavel with OpenAI Codex · exploratory

[Across the recorder](../../theories/current/opposite-drift.md) and
[its calibration](https://github.com/DenisSergeevitch/whales2human/pull/3633)
use these same track tables. If a common course persists, a **difference**
of two other tracks' bearing changes should forecast the next difference
for B and C better than their own history. Turning the recorder by any
common angle each minute cancels from each difference. Keeping the two
pairs disjoint avoids getting the same reference track on both sides.

This tests a forecast that survives one measurement problem. It cannot
establish [a listener response](../../theories/current/listener-summary.md).
A shared current, search route, unequal ranges or changing tilt remain
rivals. [#3697](https://github.com/DenisSergeevitch/whales2human/pull/3697)
had no scored relative drift on its subset using A's click pace.
[Gap keeping](../../theories/failed/gap-keeping.md) used estimated
distances. Here all four tracks contribute angles only.

## Sources and coverage before scoring

Use [these hashes](inputs.sha256) at e2a10e1003c59025ba2784c1f5ff5529a22e99de.
@lemonleks's [T-2986](../../tools/whale-minutes.md) tracks use methods
by @abarsegov. University of New Hampshire and JASCO Applied Sciences
with the ADEON and AEON teams, NOAA NCEI
[2020](https://doi.org/10.25921/0ysj-0c90)
and [2025](https://doi.org/10.25921/3xxc-dy12).
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) retain their terms.
No new audio. The metadata files changed since #3245. Use today's
versions, leaving the [earlier replay](https://github.com/DenisSergeevitch/whales2human/pull/3637)
to its authors.

I used counts and early geometry for coverage. I saw #3245 outcomes,
the studies above and [shared course](../../discoveries/shared-course.md).
All dates are spent, including the T-2069 survey, repeated recordings at
BLE and overlaps with T-1254 and T-1522. Rolling histories can contain
other windows' outcomes. I did not compare the two pairs' movements
across the cutoff. There is no fit, reserved batch or independent test.

Before seeing scores I tried nonoverlapping coverage at Blake Escarpment
(BLE). Four-minute chunks without a gap had 888 covered target pairs,
five with a gap had 264. For more distinct dates and the necessary
[timing check](https://github.com/DenisSergeevitch/whales2human/pull/3450)
I chose rolling five-minute windows with a one-minute gap and a bound
on first detection. Of 32 deployments only these four have decisions.
**Score BLE only.** The Northeast Channel (2022) has one date, coverage
only. These are counts of decisions, with repeated tracks within files.

| Recorder | Issued | Covered | Covered file times | UTC file dates with coverage |
| --- | ---: | ---: | ---: | --- |
| 2022 | 33 | 7 | 2 | 20220927 |
| BLE2018-384 | 673 | 245 | 59 | 20181125 20181129 20181218 20181219 20190410 20190826 20191003 20191004 20191030 20191031 20191102 20191105 |
| BLE2018-508 | 1094 | 384 | 82 | 20180909 20180910 20180911 20181004 |
| BLE2019-705 | 1058 | 421 | 93 | 20191030 20191031 20191101 20191102 20191105 20200126 20200608 20200609 20200615 20200626 20200706 |

## What is available

Use recorders.csv, day kind from days.csv, fit and seconds from recordings,
first from whales and clicks and bearing from minutes. The four channels
share one recorder clock at 8 or 16 kHz. No offset added. File-local
IDs refer to [directions](../whale-minutes/listen.py#L137-L177) linked
across five or more 60 s detection windows spaced 30 s apart. Echo
removal and the [copy screen](../whale-minutes/tables.py#L66-L73)
reduce duplicates. Interpolation, masked clicks, swaps and selection
using later sound remain possible. No bound on a click's arrival at
another animal. No identification of senders or listeners.

[Known faults](../../tools/known-faults.csv) for these sources:

- Use T-2986's corrected verticals, time-specific lean and channel
  assignments including HAT2019-378. Keep fit ≥70 only. Omit days
  marked other. Empty species labels remain uncertain. Repeat on sperm
  days alone. These retrospective screens cannot certify early identity.
- Do not use the old speed errors, range or depth. A bearing can wander
  by about a degree. Check a larger early change separately.
- Dead stretches cannot establish absence. Use only observed minutes.
  AEON slow clicks can mask detections. No slow-click comparison or
  AEON score. The minimum count everywhere is a coverage screen.

For every recording let m go from zero through floor(seconds/60) − 5
inclusive, stepping by one. Issue at 60(m+3) seconds. Use bearings of
minutes m and m+1, skip m+2 and score from m+3 to m+4. Require ≥15
clicks in each used minute per track. Before issuing require each
first window centre + 150 s ≤ issue time, enough elapsed time for five
closed windows at best. This is necessary, not sufficient. Do not
consult the track end. Check that deleting later minute rows and
planting rows at the cutoff leave decisions unchanged on these tables.

## Forecast

1. Use integer tenths of degrees and wrap every difference into
   [−180°,180°). For pair i,j let d be the wrapped change from the
   first to the second minute of bearing i minus bearing j. Take
   s(i,j) = sign(d), with zero for a tie. Use the same definition for
   B,C in the two later minutes. An increase is a positive change
   of this oriented angle. It need not mean greater distance.
2. Consider all target pairs B<C by numeric ID. Take a disjoint pair
   A<D. Require all six angular distances ≥15° in both early minutes.
   At minute m+1 form q(i) = (−sin bearing, cos bearing). Define
   g = (q(B)−q(C)) dot (q(A)−q(D)), rounded to 10 decimals. Choose
   the largest absolute g, breaking ties by lowest A then lowest D.
   One forecast per B,C per time if a pair exists. With comparable
   ranges, projection of a common velocity onto these axes motivates
   the sign and gives wide, aligned pairs more leverage.
3. Forecast y=1 for positive later d(B,C), 0 for negative and .5 for
   a tie. Own p = .5 + .10 s(B,C). Vote v = sign(g) s(A,D).
   Test p + .05 v, against p and the opposite vote p − .05 v.
   The step is half B,C's own vote as in #3245. This measures a
   probability adjustment. Require no later A or D. Count missing
   targets by agreement, never as silence.
4. Gain = (y−p)² − (y−p−.05v)². Average rows equally within file
   date, dates within a run of consecutive scored UTC dates, blocks
   equally. Group all deployments on one date including overlapping
   BLE2018-384 and BLE2019-705. Keep whole files including crossings
   of midnight. Report every block, miss and the largest individual
   gain and loss. Resample sorted blocks 20,000 times with replacement,
   CPython 3.11 Random(3245).choices, ranks 500 and 19,500 from one.

## Decision and sensitivity

A block win requires gain above 1e−12. Count ties as nonwins. The
only test is the inclusive upper tail under independent fair block
wins. Retire this fixed adjustment if mean gain ≤0. Call a candidate
only with positive gain, one-sided p≤.05, positive bootstrap lower
endpoint and positive mean after each one-block deletion. Otherwise
inconclusive. A miss cannot bound listening.

### What could this study detect?

1,050 scored rows from 234 file times cover 23 dates in 15 blocks.
A consistent predictor useful on three of four blocks has only .4613
chance of reaching 12 wins. Exact binomial probabilities of passing
at .50, .60 and .80 are .0176, .0905 and .6482. Drop a block and 11/14
are needed, giving .0287, .1243, .5213 and .6982 at .50, .60, .75
and .80. Sum from the threshold through n, no failed draws. Further
guards can reduce power. Repeated animals may span blocks. Proceed
for a measurement check and a fixed forecast comparison only.

### Try to break it

- Add (137m² + 803m + 251) tenths modulo 3600 at absolute minute
  index m to every bearing. Demand identical choices and scores.
  This emulates a common offset on printed rows only.
- Show equal row weights, equal file times within date, each recorder,
  sperm days only, |d(A,D)| ≥1°, disagreement of two nonzero votes,
  exclusion of the block starting 20191030 and only windows starting
  at multiples of five. Keep represented original blocks. Show how
  the gain changes for own weights 0 to .45 by its linear formula.
- On scored rows with the same four ordered IDs at two or more
  times in a file, keep p, y and geometry fixed but use each other
  time's s(A,D) in turn. Average rival losses per row. Compare on
  matched rows. Overlapping times preserve some dependence.
- Bound gain over all issued BLE rows by choosing y=0 or 1 separately
  for each missing outcome to minimize or maximize gain, regrouping
  dates and blocks. This ignores joint constraints on pairs.
- Rebuild pair choices, coverage, scores and win count with a second
  implementation. Export local rows with file, time and IDs. Preserve
  later checks separately.
