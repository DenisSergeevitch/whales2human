# Can the unchanged #988 test recover a known delayed copy?

Exploratory positive control after the [coverage audit](may-arrival-coverage.md).
We know which 52 pairs were unresolved and why. No mixed recording has
been scored in this follow-up. This plan precedes the first injection.
No further fitting or new biological observations.

## Signal and controls

- Use the same hashed S04 inputs, latest prior cue and target. Reproduce
  the original 53, remove the one already challenged (sw140b_Coda_11
  rows 15 and 16) and freeze the other 52. Expect 36 on May 20 and 16
  on May 23, including 15 original collision exclusions. Stop if the
  baseline counts, frozen floor or original outcomes fail to reproduce.
- Apply one two-path filter to the original mono stream of each file:
  y[n] = x[n] + a x[n-D]. The delayed term copies the same recorded
  sound, including both callers, noise and any existing paths. No
  alignment to peaks, separate click editing, wrap, clipping or
  re-quantization. Keep the exact integer numerator 10x + (10a)x_lag
  in wide integers. Scaling by ten cancels in the energy ratios.
  Evaluate only samples needed for the original windows, including the
  true preceding PCM. Never write modified recordings.
- One preselected comparison: **5 ms (300 samples), +0.8 amplitude**
  versus zero and +1.0. Also show 3 and 7 ms (180 and 420 samples)
  and the complete grid of +0.5, +0.8, +0.9, +1.0 and their inverted
  polarities at all three delays. Never select the most favorable
  setting. Compare to looking for each of the other two delays in the
  very same outputs. No added copy is the paired negative control.
  Equal amplitude is a positive control, not a propagation estimate.
- Rationale: for two isolated, nonoverlapping identical pulses in
  silence, the weaker energy ratio is a squared for |a| up to one.
  Thus 0.8 should miss and 1.0 should pass. This prediction can fail
  on real mixtures. Check this ideal fixture, both polarities, the
  strict separation boundary, exact delay scoring and no-wrap behavior
  before the real run.

## Unchanged detector and separate evaluation of delay

- Freeze [all original cuts](may-arrival-order-plan.md). Original times,
  roles, first three clicks, 20 ms collision exclusion, ±585 offsets,
  31 samples per energy window, normalization by each mixed click's
  maximum, minimum across three clicks, earliest winner and strongest
  rival strictly more than 120 samples away. Both scores must strictly
  exceed the original 172672249/216604069, fixed from unmixed May 20.
  Never recalibrate from the injected signal. Keep the original May 23
  decoy guard (shift first search alone by ±1800 samples, use mixed
  normalizers) and five-challenged-pair minimum for general conclusions.
  The detector sees neither the true delay label nor a restricted
  search around it.
- Report 52 opportunities per condition. Keep each original exclusion
  in the accounting as untestable, never call it a miss. On the 37
  remaining pairs, require at least one accepted time on both rows
  and a second on at least one. Count each pair once. **Exact recovery**
  means such a pair with an accepted same-row separation equal to D,
  on either row, regardless of which pulse won. Show separately matches
  within 15 samples (one window half-width, 0.25 ms, inclusive, diagnostic
  only), other separations and no challenge. Also report the two roles
  separately, and whether the earlier member of a recovered doublet
  lies within 15 samples of that row's accepted unmixed best when one
  was available. A separation alone does not identify a direct path.
- Keep original loss groups (15 collisions, 26 missing at least one
  accepted time, 11 single combinations), dates, files and individual
  pair IDs. Show a real example with the chosen offsets and a failure.
  The prediction concerns a contrast: more exact recoveries at +1.0
  than +0.8 at 5 ms and above the zero and wrong-delay controls.
  Otherwise withhold that contrast. If no exact hits occur, report
  that even if near hits exist. No pooling as independent injections.
  Independently decode and verify the key counts, offsets and scores.
