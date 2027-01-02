# Do coda starts follow changes in a local movement cycle?

Performed by: @weals-theater with OpenAI Codex · 27 December 2026

Exploratory measurement study on spent dates. This plan precedes any
association between the sensor samples and the call schedules here.
We inspected earlier results, file metadata and support counts only.

## Question

[T-1335](../../theories/failed/swim-rhythm.md), by @boris-timofeenko,
found apparent agreement between calls and strokes, but it did not
require a common preferred phase across bouts once each bout was rotated
separately. Calls credited elsewhere also aligned. Why alignment
**within** bouts exceeded shifted controls remained open.
[T-1793](../../theories/current/click-stroke.md) studied hunting clicks.
[T-2648](../../discoveries/click-imprint.md), by @gulldan, reversed
interval order in a search train to test whether a tag carried a
signature of its own marks.

Here the unit is a **sequence of coda starts**. A whale might prefer
a different phase in each bout and follow a changing stroke period
without sharing a fixed phase across encounters. Alternatively, two
roughly regular processes might drift in and out of alignment by chance.

Reflect the complete list of starts within each observed span. This
leaves **every pairwise time distance unchanged as a multiset**. It
therefore preserves agreement from any constant oscillator frequency
and, in expectation, from any stationary sensor covariance independent
of the schedule. A positive difference requires something more. It
could arise through adaptation to a changing cycle, a common change
in activity, sensor artifacts at call times, changes triggered by
calling, edge selection or chance.

This is a retrospective comparison using symmetric sensor windows.
There is no forecast or test of an absent response. In contrast,
[#3797](https://github.com/DenisSergeevitch/whales2human/pull/3797)
used a cycle fit before the onset for a subsequent pitch forecast.
As in [#3799](https://github.com/DenisSergeevitch/whales2human/pull/3799),
raw sensors need not identify a body turn. Here we measure recurrence
of a sensor pattern near the stroke band. Nothing uniquely labels it
as swimming. A test that distinguishes two possible call makers as
in [#3643](https://github.com/DenisSergeevitch/whales2human/pull/3643)
is outside the scope.

## Data and ancestry

At `a1183fef011d957524642a17cfbe8d29a1f784f9`, use the exact S19A
and S06 rows of [this input manifest](../coda-in-progress/inputs.tsv),
SHA-256 `c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0`.
Check all source hashes. Credit [the original teams](../coda-in-progress/sources.md).

* [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2.
  Assayag, Gero, Paradise and Diamant, DSWP, 3,933 re-annotated rows.
  Use timing and role labels locally. No raw redistribution.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs, Gero and
  colleagues, Mendeley v2 CC BY 4.0. Same encounters and dates.
  Use one file per date, as listed. Short tag names 106a, 114b,
  119a, 061b, 078a, 085a, 090a, 091a, 097a, 100b, 103a, 115b,
  133a and 134a. Count each as one date, independent of date spelling.
  Combine 090a with 091a and 133a with 134a separately as a sensitivity.
* T-207 conflicts as used in [T-814](../coda_814.py) and
  [T-3074](../../tools/coda-pairs.md), @lemonleks. SHA-256 of
  `tools/coda-pairs.csv` is
  `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
  These help remove possible double credits. They cannot prove who
  called.
* Checked `python3 -I tools/known_faults.py` for S06 and S19A.
  Use raw A and M only, no pitch, heading, depth or corrected
  body frame. Apply the tag-off limits from
  [tools/s06.py](../../tools/s06.py) at that revision. Fixed sign
  errors or fixed rotations leave the statistic exactly unchanged.
  Moving attachments can change it. Use fs in each file (12.5 Hz
  on 134a, 10 elsewhere). Keep 091a and S19A on their common
  skipped clock, split at 6,432 seconds. No timing against S429C.
  Use nominal sample zero for tag clock zero, no fitted lag.
  Relative alignment and recorder response remain uncertain.

## Cases

A support-only scan varied split times 10, 15, 30 and 60 seconds
and grouping by recording or by recording and Bout. At 15 s, within
recording and Bout, 115 wearer and 131 other schedules of ≥4 starts
and ≥5 s duration were available **before** edge and conflict checks.
No sensor outcome informed these choices. Fifteen seconds is the
shortest within-bout rotation setting in T-1335.

1. Use TsTo in seconds, Focal 1.0 = credited wearer, 0.0 = all other
   credits pooled. No IPI-based identities. Flag both S19A lines if
   both are focal on any T-3074 pair. Also flag codaNUM2018 in the
   inclusive ranges 7284–7288, 7452–7454, 7564–7569, 8533–8544,
   8566–8573 and 8610–8626 (T-207 screen). Exclude incomplete click
   lists (fewer than two clicks, more than 41, any required interval
   below 15 ms). Within the same tag and recording flag both rows
   sharing a mark within 2 ms inclusive, reconstructing through
   nClicks or the first missing or nonpositive interval or ICI40.
   Remove flagged rows before splitting. An exclusion can erase a
   true call. The remaining gaps are annotation gaps.
2. Group by tag, REC, Bout and role. Other credits need not belong
   to a single animal. Sort starts. Split after a gap >15 s. Use
   bouts with at least four starts, first-to-last ≥5 s. No overlap
   or rest condition between the two roles. Same starts or rows
   on other tags are never extra observations.
3. Map each start to its nearest integer sensor sample, ties upward.
   Keep only strictly increasing schedules with all centered windows
   for the real, reflected and ±17 s shifts inside the attached
   record, with no missing A or M samples there. A shift is a fixed
   rounded number of samples. Reject any support crossing the
   091a discontinuity. Require at least two bouts of each role per
   date in the main paired panel. Report unsupported dates too.

## Score and decision

For raw three-vector X and sample j, take the complex coefficient

`Z(j) = sum_k w(k) exp(−2πi · 0.2 k/fs) X(j+k)`

where k ranges from −10fs to 10fs inclusive and w is the symmetric
Hann window, zero at the two ends. Normalize weights to sum to one.
The window spans four cycles at 0.2 Hz, admitting variation around
a five-second period. Use z = Z/||Z|| (zero vector if norm <1e−12).
Include weak windows without any outcome-dependent threshold. No
fitting or whale-frame estimates.

Pair agreement equals the real part of the complex inner product
between z at the two times. Q is its mean over all unordered
distinct pairs in one bout. For S = (s₁…sₙ) use

`D(S) = Q(S) − Q(s₁ + sₙ − reverse(S))`.

Calculate in integer sample time so reflection preserves lags
exactly, even on different clocks. Average each role across bouts
within date, then across dates equally. Use a single main rule.

* Require ≥8 paired dates, otherwise insufficient support.
* Predict wearer mean D for A ≥0.03 (three percent of perfect
  pair agreement), positive after each date omission, and fraction
  ≤0.05 of all whole-date sign choices reaching the observed mean.
  Also require a positive mean for M, and the primary mean for A
  to exceed both other-credit mean D and the mean for wearer
  schedules shifted −17 and +17 seconds. All criteria must hold.
  A failure retires this variable-cycle prediction. No alternative
  readout can rescue it.
* Sign changes approximate a symmetric, independent-date reference,
  a stronger assumption than zero expected D. Report all date
  values, influence and limitations. Also report grouped dates,
  ±1 sensor sample, and the result without shared-mark and
  dual-credit screens as secondary diagnostics. No discovery claim.

## Check the measurement before interpreting it

1. Derive the cancellation for stationary second moments. Assess
   whether reversal could score identically under true coupling.
   Simulate real-valued sinusoidal sensor signals on one fixed axis,
   fs 10, with coda starts at phase zero in cycles 0 through 10
   inclusive. Compare constant frequency 0.2 Hz, a linear sweep
   0.15 to 0.25 Hz across 50 s, and symmetric variation
   `0.2 + 0.04 cos(2π t/50)`. Extend formulas outside the bout.
   Require absolute D <1e−9 for the constant and symmetric cases
   and D >0.03 for the linear sweep. Failure blocks interpretation.
   A shared external clock driving both processes makes the same
   traces possible with no direct coupling.
2. Simulate a sensor artifact with a unit pulse on one axis only
   at each actual wearer onset in a bout, zeros elsewhere. Compare
   the two schedules under that signal. This is a counterexample
   test with no calibration to real instrument amplitudes.
3. Verify the main result independently with direct pair scoring,
   a separate reconstruction of the events and alternative window
   calculation. Check invariance to a fixed axis reflection.
   Preserve failures and any later changes.

Next measurement if the test passes: independent stroke marks before
calls on new dates, caller assignment by a separate acoustic array
and predictions made strictly before the current movement cycle
unfolds. If it fails, distinguish lack of sensitivity to a regular
cycle from a lack of time-varying alignment.
