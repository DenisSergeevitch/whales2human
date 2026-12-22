# Does an unusually soft opening on A predict one on B?

@vezmenov with OpenAI Codex. Exploratory. Isojunno and colleagues'
MaskingIndicators e454459, two overnight Norwegian pairs in July
2017. I inspected the paper, censoring and quality code, time ranges,
tag distributions, counts and duplicate keys. I read
[#292](https://github.com/DenisSergeevitch/whales2human/pull/292)
and [#299](https://github.com/DenisSergeevitch/whales2human/pull/299).
No paired level scores seen. They test feeding and the first gap.
Here the target is the measured zero-to-peak pressure of the opening
click of the next marked regular search train, not a gap or the
time spent clicking in [#216](https://github.com/DenisSergeevitch/whales2human/pull/216).

## Forecast and rivals

A short inspection range may favor a softer opening in both whales.
Tag orientation, shared depth, prey, sea conditions and naval exposure
could mimic following. Treat the published audited trains as assigned
to the respective wearers, with no inference about direct paths,
off-axis transmission, received level on another tag or hearing.

- One forecast per B regular train (RC), five seconds before the
  marked onset, conditional on that train being annotated. This is
  a retrospective alignment. Issue without target features. Use
  only completed histories ending at least five seconds before issue.
  Require latest A and B ends within 180 s before issue. Use the
  five most recent **qualifying** completed trains on each tag
  before the latest one as references. All history starts within
  30 minutes of issue. Retain the same latest A for multiple B
  starts when applicable. Print reuse and check first use only.
- Use recording origins and bounds from [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
  in file order 182a,b and 186a,b (60953, 62236, 61431, 83338
  seconds from midnight, joint spans 62236–108052 and 83333–128792).
  Verify against GMTtime. Score both directions within each whole
  date, no train/test mixing and no fitted coefficients. Same
  encounters as earlier work. Exclude empty durations and collapse
  identical start and duration within tag, log differences. Check
  for overlaps and mark ambiguous histories unusable.
- For histories require >5 detections and ≤5 Hz, matching the
  released R filter, positive duration, finite zpeak0, depth_first,
  pitch_first and rms1_25, entirely inside overlap. Cap zpeak0 at
  187.9 dB before comparisons, the authors' censoring threshold.
  No absolute difference above clipping is identifiable. Target
  all distinct annotated positive-duration RC starts within coverage
  with measured zpeak0, including censored. Do not select on future
  pulse count for the primary test. Repeat requiring count/rate
  limits on B targets. Report missing levels. No imputed silence.
- For B, call the outcome soft if at least 3 dB below the capped
  median of its five latest qualifying histories including the latest.
  For A apply the same comparison to its latest versus the five
  preceding that train. The history forecast is (1 + number of
  B's six levels at or below B's threshold)/8. Context averages
  that probability with the analogous smoothed fraction among
  the three of those six most like the latest B in depth, pitch,
  noise and exposure status (sum of absolute differences divided
  by 100 m, 0.5 rad and 5 dB plus 1 for a mismatch in BP vs other,
  break ties by recency). Include the latest itself. No use of
  the paper's inferred states. Raise Context by .10 after soft A,
  otherwise keep it unchanged. Compare Brier scores to both
  baselines, a .10 decrease and a uniform .10 increase. Also check
  when B's latest is not already soft vs its previous five, and
  when latest A and B both have BP exposure codes.
- Require ≥40 targets, ≥10 soft A cues and ≥5 soft B outcomes on
  **each** date. Retain as a candidate only if the update beats
  every comparator per date by ≥.002, helps in both directions
  and all checks with ≥5 cues and survives removing each half-hour
  block. Compare with 999 rotations of the cue sequence within
  each direction, retaining target order (seed 182186). Require
  at most 5% matching the gain on each date. Otherwise retire if
  adequately sampled, mark inadequate support inconclusive.
  Report misses by row, timing and duplicate exclusions separately.
  Independently recount the forecast and verify censoring.
  Replay with python3 -I experiments/search_level.py FILE.

## After scoring

The 182 update lost and 186 improved by .001864, below threshold.
Both lost on count/rate-qualified targets. Of 39 marked decisions
removed by that gate, the differences of totals suggest 36 soft
targets. Check this by the original target rows. Separate ≤5
detections from larger counts exceeding 5 Hz. Recount at 5 or more
detections since the paper says fewer than five rather than the
R condition >5. Print the fraction of clean and removed B openings
that are soft whether or not A is soft. This probes target
measurement and calibration only. No replacement score or threshold
search. Use GMTtime and fractional elapsed seconds to verify the
joins and independently recompute probabilities.

## After the paired recount, check the measurement pattern away from the pairs

The direct check found 36 soft targets among 37 cued decisions
removed by the count and rate gate (seven plus thirty removed).
Across both cue states it found 120/124 soft vs 171/688 retained.
Check whether low-count and high-rate records also concentrate soft
openings on the 11 other tags, without using any other animal as
a predictor. I have seen marginal summaries and the paper but no
soft-conditional tallies there. For each of those tags use file
seconds alone, same latest six qualifying history rule on B, cut
relative to the most recent five, exclude missing zpeak0, nonpositive
durations and duplicate keys. No pair or exposure filters. Report
each tag, excluding groups with no contrasts from sign counts.
Require at least five failed and five passing trains per tag and
higher soft fractions among failures on at least 80% of eligible
tags for a recurring measurement warning. Also remove every 2017
tag. This checks only a property of the measured outcome elsewhere.
It cannot validate a cross-whale effect. Do not revise the forecast.
