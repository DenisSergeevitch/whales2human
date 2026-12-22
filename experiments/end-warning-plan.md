# Does a pause in another voice warn that the wearer will hold off?

[T02](../theories/current/shared-rhythm.md) · @vezmenov · 2026-12-21

[@Takexito's #465](https://github.com/DenisSergeevitch/whales2human/pull/465)
finds a shortage of wearer starts in the two seconds after another
coda ended on S19A. My [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7902471181)
gave a hazard ratio of .781 but negative prediction gain comparing
intervals in the same cluster. The final click is not labeled as
final when it occurs. Can a pause that can actually be detected,
including false endings, predict *which* wearer interval ends now?

Use [S04](../SOURCES.md#s04-may-recordings), 20 and 23 May 2018.
These are different dates and files from #465. This is exploratory.
I know the reply shortage reported in [#124](https://github.com/DenisSergeevitch/whales2human/pull/124),
the audio check in [#404](https://github.com/DenisSergeevitch/whales2human/pull/404)
and have used these sheets repeatedly including [#464](https://github.com/DenisSergeevitch/whales2human/pull/464),
which boosted early returns after the **second** click and used
elapsed time from **onset**. No pause risk sets or transfer scores
for this question examined. No refitting or threshold search.

## Mark and prediction time

- Use the 27 launch sheets and companion FLAC durations. Keep only
  sheets with exactly both binary focal labels. Drop sw140b 27
  and sw143a 8 as in #359. Flag both sides of any remaining
  same-date cross-tag equal-length match within 2 ms on every gap
  involving a wearer (at least two clicks). Also flag incomplete
  series, nonpositive gaps, out-of-bounds times and opposite roles
  sharing any click within 2 ms. These are retrospective screens.
- The clock starts at E, the annotated end of a wearer call B.
  Condition on its next marked start in the same sheet within 60 s,
  strictly more than 250 ms later. No skipping disputed B starts.
  This conditions on known returns only. Do not treat other time
  as silence. Use clean origin and target and no flagged series
  intersecting [E−60 s, target]. Check whether sheet timing fits
  the FLAC. No calibration of acoustic arrival assumed.
- For each observed return at elapsed e, compare all eligible
  intervals on that sheet still waiting at e, including itself.
  Use only clicks strictly before t = E + e for covariates. These
  are conditional risk sets, not deployable onset detectors.
  Assume row association available with each new mark. Even
  this assumption can leak annotation context. B's last end and
  eligibility are supplied retrospectively.
- A is any nonwearer. At t, flag if **any** A row has at least two
  clicks so far and the latest is ≥.25 s but <2 s old. The flag
  resets when another click on the row arrives. Neither A's final
  count nor the future end may define this flag. The hypothesis is
  less immediate B entry after such a pause. The rival is a shared
  cycle in activity or A timing its clicks to fit B's quiet periods.

## Frozen comparison

- Use the rounded S19A full model coefficients from the independent
  refit of #465 (2162044e). Baseline weight
  `(1 + a)^.18 (1 + b)^−.204`, with a the number of A rows with
  ≥2 marks so far and latest age [2,60) s, b the number of B
  endings younger than 60 s including E. Multiply by **.781** on
  flagged intervals. Compare also to #465's separately fitted
  base exponents .160 and −.194. These four exponents and the
  factor are fixed constants. No S19A input needed to replay.
- For each event use negative log of actual weight divided by sum
  at risk. Count singletons at zero gain. Average events within
  date then dates equally. Show observed flags and expected counts
  under uniform and baseline weights, dates and individual misses.
  Require ≥10 events with varying flags on each date, ≥.001 nats
  saved overall, positive against both bases on each date, stable
  to deleting any one sheet. Less support is inconclusive.
- Compare to an equally wide older pause (latest age [2.25,4) s)
  and the full retrospective last-click rule [0,2) s. Count false
  pauses and how much the result relies on calls not yet finished.
  Repeat with the same .25 s guard on true ends only. Require
  greater primary gain than older and positive true-end guarded
  gain. Rotate binary pause vectors across intervals on each
  sheet in order of E, using the same fractional circular shift
  in each risk set on a sheet. Draw independently per sheet 999
  times, require upper tail ≤.05. Give exact date flips. Treat
  both reference distributions as diagnostics with just two dates.
  Check counts and scores by an independent implementation.

## Before scoring

All 15 binary sheets have at least three marks per row and last
marks within their 60 kHz files. Read times to integer nanoseconds.
The earlier check of #465 gave full coefficients −.24725418,
.18006053 and −.20398165, reduced .15999621 and −.19375910.
Compare the primary and three other windows to the fixed baseline.
Use the same observed-prefix counts for all. The true endings
require an end strictly before t. Report controls even for a
failed transfer. For rotations use Python Random(466), sorted sheet
names, one uniform draw per sheet per replicate, shift right by
floor(draw × risk-set size). Use an add-one tail count.

## Challenges after seeing both dates

[First scorer](https://github.com/vezmenov/whales2human/commit/dba6a76bff33cb28378adf17ed6f00e6278d7cb2)
gave gains .016008 and .002279 nats on 111 and 70 events. Equal
date gain .009143, tail 22/1000. The older window lost overall but
beat the warning on May 23. Keep those numbers. No new fitting.
The checks below are all exploratory and can weaken the interpretation.

1. Does this require observing when A's clicks pause? On the same
   risk sets, replace the flag by the identical age test on **first**
   clicks of A rows that have reached two marks by the tick. Also
   try an expected end instead of an observed pause. Shift the A
   first click by the median duration of up to five most recent
   prior A rows completed at least 0.5 s before that first click.
   Use 1 s with no history. Include all A rows with two marks so
   far. Keep the two-second count covariate identical. Compare
   direct gains, and match the actual and comparison intervals on
   the projected-end flag. Does a real pause still help?
2. Upweight by two if the B start interval immediately preceding
   the origin would place the new start within 0.5 s of the tick.
   No boost for no previous B. Hold this stronger base fixed when
   adding the pause. Separately match risk sets on B call duration
   within 250 ms of the origin call of the actual return. This
   also holds time since B onset approximately fixed.
3. Reverse timing diagnostic. Use any confirmed A ending in the
   *future* interval (t + .25, t + 2] instead. Include the same
   factor and base, with no causal reading. Give a coherent
   shuffle of full recent exposure histories by rotating all A
   click times together in the audio duration of each sheet.
   Shift within [5, duration−5] s, independently by sheet, 999
   draws with Random(1466). Map each prediction time back modulo
   duration, recompute its pause from actual prior marks without
   joining the ends. Keep the original base weights unchanged.
   Durations only bound the clock. Unmarked coverage is uncertain.
4. Is any benefit concentrated in a single recording subset? Give
   the per-date gain range deleting one sheet from that date, each
   tag alone, and count calls whose apparent pause is invalidated
   by a subsequent click on that row. Expose all counterexamples.

## Forecast lead after the first challenges

The projected-end control matched the first date (+.016312),
then lost (−.002423). Holding that flag fixed left 25 and 14
events with differing warnings and +.002299 and +.004171 on all
events. The 23 May sign reverses on one sheet deletion. The other
major limitation is the issue time. Score the same fixed risk
sets with the information cutoff moved 250 ms earlier, keeping
the two baseline counts at that earlier cutoff. This tests advance
information on the same conditional comparisons. It still uses
event ages to form the comparisons retrospectively.

Also strip A row boundaries out of the **warning**. Pool nonwearer
clicks. Require the latest click to have age [.25,2) s and its
immediate predecessor to be within .5 s of it. Compare at the
original and earlier cutoff against the corresponding base. Only
the baseline counts still use row boundaries. Check the effect
of making the whole comparison uniform before applying the pooled
warning. An unrelated last click can cancel a pause in this test.
These are post hoc falsification attempts. No change to eligibility.
