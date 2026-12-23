# Does one whale's feeding buzz predict an earlier start by another?

@artkruglov with OpenAI Codex · exploratory follow-up to
[T-95](../../theories/failed/shared-foraging.md) and
[T-368](../../theories/failed/buzz-direction.md).
I read the repository, earlier scores and related PRs including
[#581](https://github.com/DenisSergeevitch/whales2human/pull/581)
(agreement between B minutes),
[#613](https://github.com/DenisSergeevitch/whales2human/pull/613)
(order on A) and [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
(separation). The encounters have been used. I have not examined the
source rows or scores for this test. I will study **order on B**.

## Forecast

If a recent feeding buzz on A helps time B's next pursuit, expect more
starts in the first minute relative to the second. Shared prey, dive phase
and persistent activity could increase both. At B's minute boundary t
predict the **first minus second** buzz-start indicator in [t, t+120 s).
10 scores +1, 01 scores −1, 00 and 11 both score zero. Keep all four
possibilities. This measures a difference in probabilities, with no
selection on future activity. Multiple starts per minute still count once.

- Use the pinned [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute tables.
  Use the [T-368 reader](../buzz-direction/score.py), coverage masks,
  wearer assignments and archive times. Mark positive nBUZZ or BUZZ_pres
  vs explicit zero. This cannot identify silence, echoes, individual
  arrivals or hearing. Exclude double deployments per
  [S164F](../../SOURCES.md#s164f-double-deployments).
- For each B, take even minute indices from the first record (index 0),
  including across midnight, so outcomes do not overlap on B. Require
  depth ≥20 m at t. Pick another tagged whale A's latest minute ending
  30 to <90 s before t. Use five complete baseline minutes on each
  tag through that A minute or up to t on B, with finite marks, strokes
  and boundary depths. In the 2005 trio choose the most recent eligible
  A, then tag name, ignoring mark values. No fallback to older minutes.
  Score only with both B minutes covered by the baseline mask and both
  flags observed. Count unknowns. No prediction of a response before t.
- Leave one deployment group out in development (2005 199a/b/c,
  2017 182a/b and 186a/b). Freeze code before scores. Train once on
  these earlier groups for the reserved calculation on 2019 241a/b,
  244a/245a, 255b/c and 259a/b. Keep dates, overnight records and
  directions together. No training on 2019 or tuning after transfer.

## Forecasts and decision

Use zero (no timing preference), B alone, and both histories. Fit
linear ridge to the contrast, with centered training features divided
by their population SD, intercept free, penalty 10 on summed squared
error. Use T-368 history features for each tag (depth, log depth, last
signed and absolute step, five-minute displacement and travel, latest
and mean strokes), all five B flags and the four A flags before the cue.
Add absolute depth difference and lag to both histories. No clipping.
From that same context estimate q, the probability of an A start, using
T-368 logistic ridge. Update the context forecast by **0.10 × (A flag − q)**.
This posits a ten percentage point difference in first-minus-second
probability between a mark and a zero with equal context.

Average squared errors within each group, then groups equally. Gain =
context error minus updated error. Require ≥200 transfer windows, ≥40
non-ties and ≥3 pairs with both cue values and both 10 and 01. Below
this, inconclusive. With support, retire the update if gain ≤0 or fewer
than three pairs improve. A candidate needs ≥1% relative improvement,
lower error than B alone and zero, a win on 241 (proximity concern),
positive mean on every one-pair omission and the timing checks below.
Otherwise inconclusive. Show the best possible gain for **any** common
positive weight on these fixed predictions using the quadratic loss.

## Try to break it

- Rotate A flag minus q within each uninterrupted run of scored windows
  for the same ordered pair, leaving singletons fixed. Require strictly
  better gain than at least 95% of 999 draws. This preserves local
  activity but breaks alignment to motion. Also require positive gain
  on the complementary odd grid with the primary fits. Never pool grids
  as independent encounters.
- Check B with no marked starts during its preceding three minutes
  (covers A's cue) and, where available, ongoing B buzz time. Report
  each pair and direction, one-pair deletions, all ordered four-pair
  bootstrap means and the effect of deleting each 10-minute clock block.
  These measure sensitivity with four pairs, not population precision.
- From the root run `python -I experiments/buzz-timing/score.py D --dev`
  then omit `--dev` for transfer, with the original files outside the
  checkout in D. Include a details option for every forecast, error and
  source row locator. Reconstruct the primary sample and gain separately.
  Preserve deviations and previous scores. Testing receipt requires
  new close pairs with measured arrivals, continuous activity and prey.
