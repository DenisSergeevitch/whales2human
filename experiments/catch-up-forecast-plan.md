# Catch-up forecast: does the time since another whale's coda ended forecast the wearer's next start on held-out dates?

Frozen before any held-out forecast with the catch-up bands was computed. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator; a separate subagent writes the independent recount from this plan and the plans it cites. Track: `[NEW]`. Parent: [T-929](https://github.com/DenisSergeevitch/whales2human/pull/929) (catch-up). Related: [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465), [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516), [T-737](https://github.com/DenisSergeevitch/whales2human/pull/737), [T-138](https://github.com/DenisSergeevitch/whales2human/pull/138). Analysis: `catch_up_forecast.py`. Recount: `catch_up_forecast_check.py`.

## Why this test

T-929 found, on all dates at once, that after another whale's coda ends during the tag wearer's silence, the wearer starts less often for about 2 s than its own cycle predicts (hazard ratio 0.79) and more often 2–4 s after the end (1.26). The listener stage asks for a **forecast**: does a call tell us what another whale does next, beyond that whale's own earlier behaviour and the shared situation? A pattern fitted on all dates can still fail to forecast a date it has not seen. T-465's single 2 s window gained +0.0014 nats per start on held-out dates and lost −0.0012 when each start was compared only within its own activity cluster. This test asks whether the whole time course (dip, then excess) forecasts better, and whether it survives that local comparison.

Caller: an annotated other voice (`Focal` = 0) on the wearer's tag. Recipient and behaviour: the tag wearer (`Focal` = 1) starting its next coda. Prediction time: any moment t of a wearer silence, using only codas finished or begun by t. Unit: a wearer start, scored against the other silences at risk at the same own elapsed time. Strongest rival: the wearer's own cycle together with the other voices' activity, running codas and onsets (#737), which form the baseline.

## Data

#901's and T-929's cohorts, unchanged: the 2014–2016 [S19A](../SOURCES.md#s19a-retagged-deployment) tags through T-465's code (1,002 silences, 959 starts, 14 dates) and the 2018 [S04](../SOURCES.md#s04-may-recordings) tags through T-738's code (244 silences, 234 starts, 2 dates). Inputs are checked against `catch-up-forecast.sha256` and T-929's input rules. The covariates come from T-929's `catch_up.py` at commit `d1959e3a` (SHA-256 `033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667`), imported unchanged. It in turn imports T-465's `own_cycle.py` (`82356744`) and T-738's `own_cycle_2018.py` (`b9d73c0a`) with their checks.

**Already seen:**

- T-929's fit on all dates and its profile.
- T-465's held-out gains for its 2 s window on S19A (+0.0014 nats per start; −0.0012 with same-cluster risk sets).
- T-516's held-out gain on S04 (+0.0072).
- #737's results for the onset cue.

No held-out score of the bands has been computed.

## Models

All use T-465's stratified proportional hazards: one free baseline per tag over elapsed time since the wearer's own last end, Breslow risk sets, ridge λ = 1, T-465's weighted Newton fit (`fit_w`). Covariates are T-929's.

- **Base (B):** a, w, run, on (other activity, own activity, a coda running, an onset in the last second).
- **Window (W):** B plus T-465's cue z (another coda ended in (t − 2, t]).
- **Bands (K):** B plus T-929's b0, b1, b2, b3 and zb.

## Score

- **Leave one date out.** For each of the 16 dates, fit each model on the other 15 dates and compute each held-out start's log partial likelihood: the linear predictor of the start minus the log-sum-exp over its risk set. The **gain** of model M over model N is the mean, over all 1,193 held-out starts, of M's value minus N's, in nats per start. Per-date gains are reported. Dates with fewer than 10 starts are not scored by date (T-465's rule) but count in the pooled gain.
- **Same-cluster risk sets.** The same procedure with each risk set restricted to silences of the same tag and the same 30 s activity cluster (T-465's `local=True`).
- **Uncertainty.** Date bootstrap of the pooled gain: 2,000 resamples of the 16 dates with replacement (`random.Random(929)`), each date carrying its held-out sum and its count of starts; percentile 95% interval. No refitting.
- **Transfer (reported).** Fit on all S19A starts and score the S04 starts, and the reverse.

## Decision

**Primary: bands over base (K vs B), tag risk sets.**

1. **Forecast value** if all of these hold:
   - the pooled gain is positive and its bootstrap 95% lower bound is above 0;
   - more than half of the scored dates have a positive gain;
   - the pooled gain without the held-out starts of the date with most starts is positive;
   - the pooled gain with same-cluster risk sets is positive.
2. **No forecast value** if the pooled gain is 0 or below.
3. Otherwise, **weak or mixed**.

**Secondary, same criteria: bands over window (K vs W).** Does the time course after 2 s add to T-465's window?

## Reported, not decisive

- Gains of W over B, with tag and same-cluster risk sets.
- Per-cohort pooled gains (S19A dates, S04 dates).
- Transfer gains both ways for K vs B and K vs W.

## Gate before scoring

Printed and committed before any held-out score: cohort sizes; starts per date and which dates are scored; the number of activity clusters with starts and the number of starts whose same-cluster risk set holds only the starting silence (those add 0 to every gain).

## Self-tests (`--test`)

- On T-929's synthetic null and postponement worlds (four tags, each its own date): the K-vs-B leave-one-date-out gain is positive in the postponement world, and below 0.005 in the null world.
- The log partial likelihood of a risk set with equal predictors is −log(size); the gain of a model over itself is 0.

## Independent check

A separate agent receives this plan, T-929's plan and T-465's plan, but no scorer. It may reuse T-929's blind recount `catch_up_check.py` at `d1959e3a`. Counts must match exactly; gains and intervals within 1e-6.

## Limits

- **Reused recordings.** The dates are the same ones T-929 used to describe the shape, and its band edges follow T-138's summary of overlapping recordings. A held-out date checks forecasting within this collection; it is not an independent encounter.
- **What a gain means.** It measures how much better the timing of other codas places the wearer's next start among the silences at risk at the same own elapsed time. It does not show that the wearer heard or replied, and a caller that foresees the wearer's restart would earn the same gain.
- **Small units.** 16 dates, 2 of them in 2018; sw061b dominates.
