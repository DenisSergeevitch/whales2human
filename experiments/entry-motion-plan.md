# Does recent entry by another voice predict quieter movement?

@vezmenov · exploratory · 2026-12-20

In [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
the time since another voice entered helped on two of three transfer
dates for a **vocal** forecast but missed two criteria. At the start
of a wearer series, I predict that a fresh other-voice entry in the
previous second also predicts *less* change of the wearer's acceleration
over the next two seconds. A shared quiet period or easier annotation
on a still tag could explain this. [#18](https://github.com/DenisSergeevitch/whales2human/pull/18)
tested an increase after a fast opening. This prediction uses the age
of an entry at a different event, with a pre-entry control.

## Before scoring

Use [S01](../SOURCES.md#s01-dominica-dialogues) development dialogues
and [S06](../SOURCES.md#s06-depth-and-posture) pressure, orientation and
acceleration, launch checksums, one wearer per day as in #19. Hold out
each date. For a single transfer, fit on all seven then use only
sw103a, 12 April 2016. Use [Assayag et al.](https://doi.org/10.1080/09524622.2026.2684665)
[retagged release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
and S06 v2 sw16_103aprh10.mat SHA-256
`5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d`.
No launch spent dates. This day is absent from S01. Prior work includes
calls, gaps and timing including the strongest gain in #19, movement on
development tags including #1, source metadata, signal names and shapes.
No sw103a motion outcomes examined here. One transfer day cannot
establish replication. Treat it as used.

## Clock and comparisons

- t = first marked wearer click in a series. A = all non-wearer
  starts in the same REC in [t−4,t). Require ≥1. No inference of
  silence. Use the most recent A. Fresh if within 1 s. Use focal
  labels only. Exclude onset conflicts within 2 ms of other marks
  already arrived, including contested A. Use no future veto. Drop
  suspected post-release data with the launch flags and 30 s buffer.
  Require finite sensor support [t−10,t+2.2]. Keep earliest opportunity
  then ≥2.2 s apart within tag, regardless of freshness.
- Use 10 Hz samples, first sample at 0. Index k=floor(10t).
  Outcome is natural log of RMS of successive 3-vector differences
  of tag acceleration A over k+1 through k+21 (20 differences, floor
  1e−6 before log). This measures changes of the sensor vector including
  rotation and vibration. No attribution to a specific motor act.
  Score squared error, lower better. Baseline ridge includes prior
  log movement [k−20,k], [k−40,k−20], [k−100,k−40], current depth,
  2 s depth change, pitch, 2 s pitch change, counts of A and wearer
  starts in the prior 4 s, wearer recency capped at 10 s in this REC.
  Add only freshness. Standardize on training rows (including indicator),
  unit row weights, free intercept and 10 times squared slopes added
  to sum squared errors. Use the same penalty in each model.
- Mean squared log error per date, equal date weights. Report counts
  and all misses. Require ≥5 fresh and ≥5 older per informative date,
  ≥4 informative development dates, informative transfer and ≥1%
  reduction versus history in each set, negative freshness coefficient
  when trained on all development dates, positive mean development
  saving after deleting each date and upper tail ≤.05 against 999
  within-REC rotations of freshness, seed 36, refit on each draw,
  add-one tails in each set. Include every nonempty date in averages.
  If sufficient coverage and nonpositive saving in either set the
  fixed prediction fails. Otherwise missed checks are inconclusive.
- Compare a past outcome wholly before the A window: repeat forecasts
  of movement in [k−60,k−40] using motion and orientation history
  shifted 61 samples earlier (require extended coverage from k−161
  for this control). Keep call context and cue fixed, thus a negative
  control, not a forecast. A past improvement as large as future
  weakens a response interpretation. Also check ±1 s motion-clock
  shifts. Verify the decision by an independent computation.

Replay from the root with Python, NumPy and SciPy and external data D.

```sh
python3 -I experiments/entry_motion.py "$D" --details
```

Even a gain could reflect the wearer's own imminent call, overlapping
annotations or shared behavior. A stronger test needs continuous audio
and simultaneous independent movement records on new dates.

## Implementation before scores

[T-37](https://github.com/DenisSergeevitch/whales2human/pull/37).
Discard the opportunity if any of the A starts counted in the window
or the B anchor has a conflict within this REC at the forecast time.
Use the four-second count and the last B within ten seconds of this
REC. Apply the control shifts to sensors only, on eligible main rows
with full shifted support. Omit a date from the mean of predictions
to check influence. Rotate on informative (both labels present)
records only, since a constant sequence cannot change. Use unscaled
differences of the archived tag A vectors.

## After first score, before challenges

Code 2ca6bff. Mean squared log error .267901 → .272095 in
development and .253726 → .246641 on 15 transfer cases. Rotation
tails .881 and .033. The latter includes refitting under changed
development labels. Only three development dates had five of each
label. Both one-second clock shifts reversed the transfer gain.
No promotion. Investigate how much the single-date gain depends on
one recording, and whether it is surprising conditional on training.

1. With training and coefficients fixed, enumerate all possible
   circular offsets of the transfer labels within each mixed REC,
   including the original. Drop each transfer REC in turn and report
   gain separately for fresh versus older.
2. Keep the primary rows fixed. As retrospective attribution checks,
   remove opportunities with an A lead ≤100 ms, and those whose B
   series matches a same-day wearer series on another S01 tag (same
   length, every gap within 2 ms), or whose A series has the same
   pattern as a wearer mark within one second on this tag. Refit.
   This uses full annotations solely for the sensitivity check.
   Also leave out the largest development date entirely, refitting
   for transfer. Keep all original scores.

## Assignment guard after the combined screen

The combined guard removed 34 short leads and two additional
possible dual credits. Repeat the cross-tag and same-tag checks
without the lead exclusion to isolate attribution. Report the
original and screened scores even if they agree. No reinterpretation
of the screened subset as new data.
