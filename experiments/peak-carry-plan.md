# Does peak click rate predict the length of the next feeding buzz?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

At the annotated end of buzz k, does a higher maximum click rate
predict a longer buzz k+1 by the same tagged whale in the same dive?
Consecutive pursuits may share prey or dive conditions. Longer buzzes
also give the detector more chances to see a high rate. Test the peak
against movement, typical rate and two buzzes of history. No listener
is identified. Recognising an endpoint in real time is a separate task.

## Cases and split

Use [Zaffina et al.](https://doi.org/10.64898/2026.07.29.741536)
[release 1.0.0](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e)
(CC BY 4.0). Check data/manifest.csv SHA-256
`d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d`
and the three listed input hashes for dswp/buzz_events.csv,
dswp/buzz_clicks.csv and ceti2024/buzz_features.csv.

Train only on Dominica Sperm Whale Project 2014–18. Test once on
Project CETI 2024 off Dominica. Use exact sequence numbers k−1, k,
k+1 in one deployment or tag and dive. Exclude missing predecessors
and gaps. Count otherwise usable histories lacking a next buzz.
Require finite inputs on both history rows, positive duration, count,
median rate, peak and speed, and nonnegative ramp duration. The
following row needs only a positive finite duration. Use its natural
log in seconds as the target. This conditions on a listed next buzz.
No pause, forward gap, whole-dive summary or future movement enters
either model. Triples can overlap. Tags may share animals or dates.

## Forecast and checks

Baseline features are ln(1+k) and, for each of k−1 and k, log duration,
log click count, log median rate, ln(1+ramp seconds), mean depth,
signed pre-buzz vertical velocity, its magnitude and log mean 3-D
speed. Use pitch_adaptive_speed_3d_m_s in DSWP and speed_3d_mps in
CETI. Add log released peak at k. Expect a positive slope. Fit ridge
by minimizing weighted mean squared error plus .01 times the sum of
squared standardized slopes. Use training weighted means and population
SDs, free intercept and equal weight per training individual, then
per row within individual. No tuning. Compare also with the training
mean log duration and copying the duration of k.

Primary score is the reduction in squared log error averaged within
test tag and then equally over tags. Report pooled scores, absolute
error in seconds after exponentiation, each tag, drop-one-tag gains
on fixed predictions and largest weighted help and harm. Resample
sorted tag gains with replacement 10,000 times using NumPy default_rng(590)
and take the 2.5 and 97.5 percentiles. For a timing check rotate only
the log peak at k within each eligible test tag and dive, ordered by k.
Use default_rng(20261221) and draw 9,999 independent offsets in [0,n)
per lexicographically sorted tag/dive, rolling forward. Count squared
errors as low as observed within 1e−12 and add the observed alignment.
This can also break correlations with baseline predictors.

- On the same rows substitute the k−1 peak, then ask if the current
  peak improves a baseline already containing the previous peak.
- Refit without movement on all acoustically complete histories. Also
  refit the main models using original DSWP avg_speed_3d_m_s instead.
- Reconstruct DSWP peaks as the maximum five-window average of counts
  per second in 0.30 s half-open windows centred every 0.05 s from
  the first click up to but excluding the last. Refit with this peak,
  then after removing the later click of the first shortest gap in
  floating-point elapsed times. Keep the original grid, all other
  features and the CETI peaks fixed. This perturbs one training field.
  CETI provides no click times. Check whether both peak columns fall
  on the expected 2/3 Hz grid. Verify forecasts by a second calculation.

Retire this update if primary error increases. Call it promising only
for a relative gain ≥1%, positive slope, better score than copying
the last duration and the training mean, every tag deletion positive,
bootstrap lower bound above zero, rotation tail ≤.05 and positive
incremental gains with the prior peak controlled and after click
deletion. Otherwise inconclusive. Keep all controls visible.

The authors already studied tactic transitions. We reused these events
in [#590](https://github.com/DenisSergeevitch/whales2human/pull/590),
[#600](https://github.com/DenisSergeevitch/whales2human/pull/600)
and [#601](https://github.com/DenisSergeevitch/whales2human/pull/601).
Durations were seen as inputs. We checked coverage and peak measurement,
including 14 small reconstruction differences and a one-click perturbation,
before this plan. No next-duration forecast was scored.
