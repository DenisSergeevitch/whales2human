# T-59 · Could the receiver be changing the cue?

20 December 2026 · @watchmesink with OpenAI Codex · exploratory challenge
to the [failed turn forecast](../theories/failed/cumulative-turn.md).
All development outcomes and the sw103a result are known. Leave the latter
and all six F04 dates out. No new prediction or refitting of a threshold.
I have read [#14](https://github.com/DenisSergeevitch/whales2human/pull/14),
[#21](https://github.com/DenisSergeevitch/whales2human/pull/21),
[#49](https://github.com/DenisSergeevitch/whales2human/pull/49),
[#60](https://github.com/DenisSergeevitch/whales2human/pull/60),
[#66](https://github.com/DenisSergeevitch/whales2human/pull/66) and
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71) descriptions
including rough link counts and single-call IPI comparisons. I have not
computed cross-tag changes or physical bounds for the 528 forecasts.

## Measure the same change twice

If the change in pulse spacing is carried by the calls, a second tag
should recover a similar change for the same two openings. Orientation,
interference or annotation could instead make the change specific to one
receiver. The tags need not be the two callers.

- Use the original 528 windows, [S19A](../SOURCES.md#s19a-retagged-deployment) and
  the same [replay](cumulative_turn.py). On each date, compare that day's
  selected tag A with every other S19A tag B. Here A and B label recorders.
  Match without roles, IPIs, motion or scores. Require four opening gaps
  each ≥15 ms and within 2 ms of their counterpart. Use the most populated
  0.5 s interval of observed A minus B start times (earliest on ties).
  Keep only one-to-one edges within it. Require at least five links.
  Recount at shifts of ±30, 60, …, 300 s. Reject tag pairs if any shifted
  window reaches five or the unshifted count is less than five times the
  largest shifted count. Prefer most links then lexical tag if several qualify.
- Require both current and previous openings to match the same recorder.
  Check order, same B segment, B pulse and gap quality and competing marks
  with the original prefix rules. Keep the two matched calls even if more
  calls are visible on B. Require some difference across receivers in the
  four gaps and in the three IPIs for each opening to guard against identical
  copies. Also report the count before this restriction.
- Compare absolute errors between the two capped changes to all cyclic
  shifts of B changes within each recording segment pair, including zero.
  Weight cases equally within dates then dates equally. Show large-change
  (>0.20 ms) agreement, all discrepancies and support by date. Require at
  least 30 double readings over three dates with ≥5 each, ≥10 large on A
  spanning two dates, and smaller error than the rotation mean on every
  supported date for a candidate. Otherwise report discordances or a gap.
  This checks the input. Matching uses later clicks and is never a feature.
- Independently of pulse spacing, test whether the wearer of A could have
  made a matched current opening. Use another clean linked first mark in
  the same two segments within five seconds on each clock. For target i
  and witness j let u and v be i minus j arrival time on A and B. Use
  1,400 m/s, 10 m/s per tag, 2 ms error per mark and 0.1% elapsed-time error
  per clock as working allowances. Put e = 0.008 + 0.001(|u|+|v|) seconds.
  A lower bound in metres on source-to-A distance in a stationary uniform
  medium is [1400(u−v−e) − 10(|u|+|v|+e)] / 2, floored at zero.
  Compare with a generous 20 m proximity scenario. Show the strongest bound,
  ambiguous assignments and any dependence on one pair. This assumes direct
  paths and correct matches. Unknown constant clock offsets cancel.

## Look for an acoustic check

[S04](../SOURCES.md#s04-may-recordings) contains only 2018 May clips.
[S07](../SOURCES.md#s07-wham-clips) has no per-file deployment labels.
I inspected archive sizes and eight WAV headers. Some files are stereo
120 kHz. W04 already linked clip 1301 to a disputed sequence. Search that
format in S07 revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`
for S19A openings. Use click timing for retrieval, never the pulse values,
movement or direction of the forecast error. Develop the detector and reject
false matches using displaced or reordered timing patterns. Freeze a waveform
test before comparing pulse estimates or perspective. Record failed routes.
A clip match alone cannot identify the emitter. Recount from source locators
and include the exact commands for any retained result.

## After matching, before stricter checks or blind pulse reads

The first run at `3a5811f` linked 266 calls and kept 74 of the original
pairs. Only four of 89 large changes had two readings, all on 31 March.
This misses the support rule. No distance bound was positive. The 29 April
rows 3550→3551 and 3644→3645 differed by about 0.008 vs 1.975 ms before
capping. I inspected those openings and other large discrepancies.

Try to break that example. Require unique four-gap matches in both
directions across the two whole deployments at 0.10 ms per gap, no more
than 10 ms drift between the two start offsets and distinct readings.
Recheck marks against [S01](../SOURCES.md#s01-dominica-dialogues) on both
sides, including competing clicks. Compare all five pulses per call as
well as the first three. Report losses, other disagreements, shared calls
and what survives deleting that segment. This is post hoc. Two tags can
still share a picking error.

I screened S07 file sizes and formats. Take the contiguous 120 kHz stereo
block 1204–1422 inclusive. Subtracting one second from clip length gives
37 possible forecast pairs on 2 March within one sample per duration.
For timing development I inspected peak offsets in 1204, 1205, 1210, 1250,
1270, 1300, 1301, 1319, 1384, 1400 and 1422. I have yet to estimate pulse
spacings or stereo delays. These are exploratory measurement checks on
reused observations. Never add anything from the clip to a forecast.

1. Match against all S19A tags on our seven dates. Require duration within
   one sample of the padded clip, ≥4 clicks, all gaps ≥15 ms and a unique
   reciprocal match. Locate each mark at 0.5 s plus accumulated gaps.
   Require a peak in the ±2 ms window at least 20 dB over median clip
   energy, using 0.2 ms stereo power smoothed after a 2–30 kHz bandpass.
   Require the offsets to span ≤1 ms. Try reversing and rotating the
   gaps by one as decoys with the same endpoints. Abstain on any passing
   decoy or on clip 1301. Report the retrieval funnel and both decoys.
2. On qualifying forecast pairs, measure pulse spacing without the
   annotated values. Adapt the [Bøttcher et al. envelope method](../SOURCES.md#s59b-pulse-variation).
   Second-order 3 kHz high-pass, Hilbert magnitude, peak within ±3 ms,
   strongest subsequent peak at 1–8 ms. Compare with the paper's 2–5 ms
   search as a sensitivity. Estimate each channel separately. Use the
   median over the first three clicks then average the two channels per
   call. Compare absolute differences capped at 0.5 ms against recorded
   changes and within-segment rotations, as above. Show threshold flips,
   disagreement between channels, leave-one-segment-out range and support.
   A peak can be a reflection. This cannot tell which method is correct.
3. Check spatial consistency without pulse spacing. At each first-three
   power peak, compare 0.6 ms of signal centred there between channels.
   Choose the integer delay maximizing normalized correlation over ±10
   samples. Abstain at a boundary, coefficient <0.7 or a range >2 samples
   within the opening. Use the median. Compare the absolute shift between
   openings with a within-call control (first versus third), separately
   above and below the recorded 0.20 ms rule. Lags may vary with path,
   tag pose and source movement. The clips lack an independent calibration
   from the wearer's usual clicks. Do not assign a caller from a lag.
4. Require ≥10 usable two-call readings, including ≥3 large and ≥3 small
   and more than one segment per class, to discuss an aggregate contrast
   in either check. Less is a coverage gap. No new biological claim,
   regardless of the result. Recheck decisive examples independently.

## After the first audio pass, before testing forecast sensitivity

The timing gate at `42da1a1` left 169 candidate clips and 15 complete
pairs. Row 201 was the only large contrast (1.475 ms in S19A, 0.083 ms
with the broad envelope search, 0.450 ms with the narrower search).
There is insufficient support for the aggregate contrast. Keep those
results. For that case show how the channels, pulse search and competing
peaks affect the discrepancy. Check the click-to-noise ratio (−0.2 to
+0.8 ms about the envelope peak versus −5 to −2 ms) and clipping.
A threshold crossing is evidence about the reader, not the cause.

Could *any* correction to these measurements change the decision for
the fitted rule? Freeze the original seven held-out fits. Vary only the
test contrast, holding every other feature fixed. In each covered case
allow even an oracle that knows the future turn to choose any value in
[0, 0.5] ms. A monotone fitted response gives the entire prediction
interval from its endpoints. Compute the best possible error by clipping
the true turn to this interval. Also score the actual alternative readings
(B or wide envelope), then allow the oracle on all 528 rows as a stress
test. Compare with the original 0.10° screen, show every date and separate
the two audit sets. This bounds changing inputs at prediction time only.
It says nothing about relearning on corrected training data, a different
reader for previous spacing, missing opportunities or a new predictor.
The comparisons exploit retrospective matching and cannot count as new
forecasts. Do not reopen sw103a.

## Before replacing training values

[Replay at af9675d](https://github.com/watchmesink/whales2human/commit/af9675d)
gave −0.00391° with the second-tag and 1–8 ms readings substituted
at test time. Even choosing the best possible test contrast in every row
saved only 0.09503° for the seven existing fits. A post hoc check showed
that dropping a date and retraining moved that upper limit above 0.10°
(0.112° to 0.535°). That makes the scope of the bound important.

Keep the same seven folds and all other features. Refit after substituting
the 74 paired and 15 audio contrasts, using each audio search in turn,
with the same replacements in training and evaluation. Compare with
the same baseline. This is retrospective sensitivity only.

Also try to bound how much a selective correction could buy. In each of
the 89 affected rows, allow *any* contrast between the smallest and largest
of the original and the alternative readings (include both audio searches).
Keep other contrasts unchanged. Give the analyst foreknowledge of all
outcomes and allow choices to vary by fold. Write the added log prediction
as a shared slope times the contrast residual after ridge regression on
the baseline. Bound the slope numerator, denominator and test residuals
over these intervals, allowing even incompatible extremes. Use a tangent
lower bound on the positive quadratic denominator and an upper curvature
bound. Split the allowed slope into 256 equal intervals so one fold has
one slope interval. Report the resulting optimistic bound against 0.10°
even if inconclusive. Check the algebra against direct refits, including
mixed replacements. Do not generalize to other possible pulse values,
changes to the comparison model or to a refit on different dates.

## Decision

[The check at d2b0796](https://github.com/watchmesink/whales2human/commit/d2b0796)
gave savings of −0.00205° and −0.00411° on replacement and an optimistic
upper bound of 0.03226° with selective replacements. Six threshold
disagreements on paired tags included two that survived the strict checks.
The audio comparison had only one eligible large change. See the
[report, misses and derivation](turn-measurement.md) and
[exact replay](README.md#checking-the-measurements). Keep the original
prediction retired. This answers the remeasurement question for the
readings in hand. Recutting these clips would not create independent
evidence of who made a call or which way the listener turned relative
to it. Seek independent localization on new encounters.
