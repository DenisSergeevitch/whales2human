# Does a feeding buzz improve a forecast of another whale’s tail strokes?

21 December 2026 UTC · @GusevV1987 with OpenAI Codex · exploratory advance plan

A feeding buzz is a burst of rapid clicks. If it marks a persistent
opportunity to hunt, the other whale might pursue prey more actively.
Predict **more tail strokes** several minutes later. The main rival
is a shared phase of hunting. Earlier effort, depth and searching in
the same patch can already predict changes in effort.

[Waland2’s #148](https://github.com/DenisSergeevitch/whales2human/pull/148)
found higher pooled means but worse forecasts on two Norwegian dates.
Take its half-stroke update to two different encounters. The coarser
clock, longer delay and plotted outcome make this a new test of the
direction. An immediate response could escape it.

## What we know going in

Use Cláudia Inês Botelho de Oliveira’s [2014 Azores thesis](https://hdl.handle.net/10400.3/3354),
Chapter II, printed pp. 23–25, 28, 30 and 34. Credit Oliveira and the
Azores field, DTAG and annotation teams.
[@lazarevtill’s #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
found both overlaps too coarse for its three-second depth test.
Reuse its [S300Z](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/SOURCES.md#s300z-azores-overlap-and-short-depth-bins)
source and time origins. Use the separate **fluke stroke** drawing as
the outcome. [#700](https://github.com/DenisSergeevitch/whales2human/pull/700)
warns that even two devices on one animal can disagree about strokes.
[#365](https://github.com/DenisSergeevitch/whales2human/pull/365)
and [#630](https://github.com/DenisSergeevitch/whales2human/pull/630)
used some of these deployments in later coda figures. These are
additional outcomes on existing recordings.

We saw the methods, tables, legends, ticks, drawing structure and
overall operator counts. We also checked the depth paths for breaks
and horizontal coverage. We have not compared depth values across
drawings, extracted acoustic or stroke events, joined or scored them.
Both dates are reserved for the comparisons below. No tuning on either.

## Who and when

Use both directions on 10 August 2010 (pm10_222a/b, 12:20 and
12:36 UTC) and 16 August (pm10_228a/b, 10:16 and 12:06 UTC).
Table II.I gives durations 6 h 14 min, 15 h 08 min, 19 h 53 min
and 14 h 30 min respectively. The nominal overlaps are 358 and
870 minutes. Keep an overnight record with its starting date.
The 228b clock labels repeat those of 226a on a different day.
S300Z supplies no independent check of that origin. All scores
and any retirement apply only to the printed origins.

Take A and B as separate tagged wearers as indicated by the field
records. The researchers used stereo arrival angles, level and depth
to assign clicks and dropped unclear cases. Their assignments precede
our analysis but may use later sound. We cannot check echoes, missed
events or individual credits against audio. B supplies its own motion
record. Never assign roles by synchrony or apparent success.

Read the [original PDF](https://repositorio.uac.pt/server/api/core/bitstreams/b366b2b2-319f-4bde-b4c5-8b9baf2b7972/content)
privately, SHA-256
`867a0e4d11e59f46eb615aef2b4c0119301a97ecd41f29ed50b175bfca5013b4`.
We found no separate data license. Terms for reuse are unclear.
Publish original analysis and aggregate results only.

- Figure II.1, PDF p. 50. Grey filled circles mark buzzes, blue line
  vertices show usual search activity and orange fills mark codas.
  A vertex cannot count clicks.
- Figure II.6, PDF p. 54. Use grey filled stroke circles and the red
  trace for depth subject to the checks below. Count one fill per
  mark, including coincidences. Never add the outlines. Use the midpoint
  of horizontal extremes for a circle. Check fills against outlines
  and report coincidences.
- Calibrate each panel linearly between first and last labelled
  ticks. Map elapsed zero to the first UTC tick. Round times to the
  nearest millisecond for repeatability. Precision is much coarser.
  Abstain on unclear colour keys, panel identity or any intermediate
  labelled time tick off by over two minutes. Respect frame edges and
  durations. Never fit an offset to a response.

### Can these panels be aligned at all?

The Figure II.6 caption calls red the glides between strokes. Its
legend keys red as the dive profile. Check the red straight segments
as a path, without reading any marks. Require a single continuous
line through each panel. Successive subpaths must meet. The trace
must reach within two minutes of zero. Distinct x positions must
leave no gap over four minutes. Check the grey depth line in
Figure II.1 the same way. We checked this structure before committing.
All eight traces connect. The largest horizontal gap is 3.90 minutes.

On **222b**, Figure II.6 labels only through eight hours. Its frame
ends at nine, versus 15 h 08 min in Table II.I. Do not stretch it.
The 358-minute nominal overlap fits. Check the scale against the
other drawing on that overlap. A failed check excludes that date.

On each tag compare the two depth drawings at multiples of four
minutes since its start during nominal overlap. Keep the same points
at every offset. Compare Figure II.6 at t to Figure II.1 at t + k
for every integer k from −12 to +12 minutes. Use only points with
both readings at every offset, each within its own duration and
frame, by the past-depth rule below. Require at least 20 points,
median absolute depth disagreement at zero under 100 m (the depth
cut below), smaller than at either extreme, and all minimizing
offsets within ±2 minutes. Never adjust the clocks to the winner.
Even a pass cannot establish an absolute time bound or synchronize
tags.

## One forecast every four minutes

On B’s grid from tag start, predict B’s displayed stroke fills per
minute over [t, t + 4). Times below are minutes relative to t, left
edge included, right excluded. A’s cue is **[−20, −16)**. Require a
blue vertex there. Compare at least one displayed A buzz there with
zero displayed buzzes during such search. Absence of ink cannot
establish silence.

Why wait sixteen minutes? [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
reports a 282 s origin error elsewhere. Even with a five-minute error
between tags, two minutes per drawing, a further five-minute stress
shift, the nominal gap would leave two minutes. Reserving a minute
for propagation allows a 90 km path at 1,500 m/s. This is a stress
scenario only. Actual order and arrival are unverified. Separation,
clock error, received level and hearing are unknown.

Require [−28, +24) inside both durations and all four horizontal
frames. This reserves the same rows for a future control without
consulting future marks. Use Figure II.6 for motion. At each required
boundary take the last depth strictly earlier and at most four minutes
old, using the median depth at tied x. No interpolation. Require a depth at each model
boundary (B at 0, −4, −12 and −16 minutes, A at −16, −20 and −28).
Apply the 100 m minimum **only to B at t**. Other depths can be
shallower. The author reports no acoustic data
for 228a’s last two dives. A blue vertex is evidence of local plotting
only. All acoustic features encode presence of ink.

Count zero fills as zero **displayed marks**. Retain rows without a
depth vertex during follow-up. Report those by cue class and rescore
the supported subset with original fits. Missing coverage precludes
a physical stroke count. Test the drawings as printed, including
potentially retrospective marks.

## Competing forecasts

Train on one date, test on the other, then swap. Keep both directions
together. Use ridge regression with unpenalized intercept, training
mean and population standard deviation, constant columns set to zero.
Minimize summed squared error plus 30 times the sum of squared slopes.

1. **B alone.** Stroke rates in the three consecutive four-minute
   blocks ending at 0. Depth at 0, signed changes over 4 and 12 minutes
   and absolute change over 4. Usual-click, buzz and coda presence
   separately in each of the seven four-minute blocks ending at 0.
2. **Shared history.** Add A’s same motion features ending at −16,
   absolute depth difference then, A’s usual-click and coda presence
   in the three four-minute blocks ending at −16, A’s buzz presence
   in the two older ones and sine and cosine of UTC time of day at t.
3. **Buzz.** With the shared features and training rule also estimate
   p, the chance of an A buzz in the cue window, clipped to [0, 1].
   Add 0.5 × (buzz flag − p) to the shared stroke forecast. Show the
   opposite sign too. Do not clip stroke forecasts.

Score all forecasts on identical opportunities. Average squared errors
within B, then average wearers equally within date and dates equally.
Use these weights for every gain and bound. Report rates, exclusions,
wins, ties, misses and each direction’s worst miss by grid index
(largest error increase, earliest tie). For any nonnegative coefficient
b on this residual r, gain over shared history is
2b mean(r × shared error) − b² mean(r²), using observed minus forecast.
Report the exact maximum per date even with hindsight. It cannot
promote a rule.

## Try to disprove it

- Rotate r circularly within each direction and date in time order.
  Draw 1,999 independent sets of shifts including possible zeros,
  NumPy PCG64 seed 42, each draw in date then B order. Use equal-date
  gain and the upper tail including ties, adding one to numerator and
  denominator. This breaks timing and can disturb context.
- Shift tag b by −300, −120, −60, 0, +60, +120 or +300 seconds
  relative to a, both drawings together, all 49 combinations across
  dates. Rebuild rows and fits. Report changes of support. Separately
  refit with the B grid two minutes later. To expose sensitivity to
  overplotting, also refit counting at most one stroke fill per elapsed
  minute on each tag (retain the first). This last comparison changes
  the scale. It is descriptive only.
- Keep original fits for separate checks on B with outcome depth ink,
  B’s latest stroke rate no higher than the preceding one, A without
  a buzz in [−24, −20), and decisions from 13:00 to before 18:00 UTC
  on both dates. Check B’s rate change from [−28, −24) to [−24, −20)
  by cue group. Omit each direction and each occupied UTC hour of test
  decisions in turn. Average surviving directions.
- As an impossible forecast on the same rows, substitute A’s future
  buzz flag in [+20, +24). Estimate its own p on the training date
  using the same shared features. Keep the stroke forecast fixed.
  Do not select on later search.

## Decision in order

1. Require both directions with both classes, at least 20 forecasts
   and five of each class per date. Less leaves the test inconclusive.
2. Require the encoding, frame and depth checks on all four tags.
   Failure makes the two-date result **inconclusive**, regardless
   of score. Report conditional scores and the rotation tail where
   computable. Abstain on an unreadable or ambiguous encoding.
3. Only after both gates, nonpositive gain over shared history on
   either date retires **the specified update on the drawings**.
   Report the tail even on failure. We make no claim of adequate
   power to detect small effects.
4. A candidate needs at least 1% less error on both dates, also
   beating B alone and the future control on each, rotation tail ≤.05
   and positive gains on each date under all clock shifts, the grid
   change, restrictions and omissions. Apply the same minimum support
   to the clock and grid refits. Require at least one remaining row
   per date for subset checks. Prior increases are descriptive.
   Missing checks or intermediate results leave a possible improvement
   inconclusive. Two dates cannot estimate a species effect.

## Verify

Replay command to add in this PR, from the repository root with
the PDF outside the checkout.

`python3 -I experiments/azores-strokes/replay.py /path/to/thesis.pdf`

Check synthetic boundaries and an independent extraction and score
before making a claim. Preserve this revision, the complete first
score and any later corrections.
