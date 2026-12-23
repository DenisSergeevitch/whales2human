# Does the pace of a feeding buzz predict the following pause?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory, before scores

The [authors](https://doi.org/10.64898/2026.07.29.741536) already
describe pause differences between foraging tactics. Here we ask
about the **incremental out-of-year forecast** from one median
click rate. A busier pursuit could require longer recovery. The
rival is that duration, dive phase and motion already carry this
information. This is a single-wearer control for cross-animal
predictions. There is no paired listener in these data.

## Prediction and split

Use Zaffina et al. [release 1.0.0](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e),
pseudonymized tables under data/, CC BY 4.0. Freeze at the annotated
last click. Predict post_buzz_pause_s, time to the next derived
echolocation event. This is neither time to the next buzz nor
verified silence. Segmentation is retrospective. No claim that
a live observer knows which click is last.

- Train on all complete DSWP 2014–18 rows in dswp/buzz_events.csv
  (SHA-256 69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a).
  Test once on Project CETI 2024 ceti2024/buzz_features.csv
  (1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27).
  Both off Dominica. Different years, possibly overlapping animals.
  No crosswalk. Units within CETI are released tags, not verified
  independent whales or dates.
- We inspected schemas, predictors, completeness and prior literature.
  Before this test we know 3649/3686 and 227/336 complete rows.
  Require finite selected fields, positive rate and duration,
  nonnegative pause. Preserve zero. Never fill missing labels.
  Use file row, unit, dive and order. Do not join by dive alone.
  Explain exclusions. No scores or pause distribution inspected.

## Frozen scores and controls

1. Target Y = ln(1 + pause in seconds). Reference has ln(buzz
   duration), mean buzz depth, signed pre-buzz vertical velocity
   and ln(1 + order within dive). Add ln(median_click_rate_hz).
   Estimate the direction on DSWP alone. Also show an intercept
   and tempo alone. No future kinematics, total dive size, predicted
   end-of-dive flag, speed after, or time to next buzz.
2. Fit weighted ridge regressions with free intercept and penalty
   .01 times the sum of squared standardized slopes added to
   weighted mean squared loss. Each training individual has equal
   weight, events equal within individual. Use corresponding
   training means and population standard deviations. Floor
   predicted log pauses at zero. No model selection. Average test
   losses within unit_id then across units. Primary gain is
   reference MSE minus added-rate MSE. Give every unit, pooled
   event result, deletion of each test unit and a raw seconds
   check using mean absolute error after expm1. Separately predict
   the paper's very long class (>6 s, excluding 6 exactly) by
   the same linear ridge fits to the indicator, clipped to [0,1],
   using Brier error. Print case-level forecasts and misses.
3. Fixed test-side alignment check. Keep fitted weights frozen.
   For 9999 draws, independently rotate rates along eligible
   orders in each (unit,dive), allowing zero. NumPy default_rng
   seed 20261221, lexicographically sorted string keys, one vector
   of 9999 offsets per dive, forward rolls. Count ties against the
   actual gain with tolerance 1e-12. Add one to numerator and
   denominator. This breaks the alignment with other features too.
   Also report a 95% equal-unit bootstrap interval on paired gains,
   10000 draws with replacement, sorted units, fresh seed 577.
4. Prespecified challenges on both sides of the split, fitting
   afresh each time. Add the preceding ln(1 + pause) to both
   models only at exact order−1 within a dive. Separately add
   ln(1 + ramp_up_duration_s) to both instead. Also train with
   duration and order only as context to reach the acoustic sample
   (330 CETI labels). Check the original full forecast excluding
   the last released event in each test dive and excluding singleton
   test units, separately. No post hoc replacement of the primary.
5. Call an improvement promising only at ≥1% relative MSE reduction,
   lower error than the training constant, a positive lower bootstrap
   bound, alignment tail ≤.05, and positive gain on each unit
   deletion and the prior-pause and ramp checks. Retire an update
   that raises error. Treat fragile gains or too little coverage
   as inconclusive. Report divergent metrics. Do not treat events
   within a dive as independent or infer an acoustic effect on
   another animal. Verify predictions by a separate implementation.
