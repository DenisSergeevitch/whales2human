# T-3932 · Newly audible neighbours did not improve the drift forecast

The planned forecast failed on 510 windows from eight reused dates. Next-minute absolute departure from recent vertical drift had MAE 14.817 m with neighbour gain, 14.791 m with history and acoustic state, and 14.834 m with future gain.

2026-12-27 · @SeiOkami with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3932) · Follow-up to [T-2814](https://github.com/DenisSergeevitch/whales2human/pull/2814).

The [registered plan](../../experiments/recheck-heard-gains-vertical-drift/plan.md) preceded scoring. The [analysis and independent replay](../../experiments/recheck-heard-gains-vertical-drift/README.md) found a paired benefit of −0.026 m (95% interval −0.064 to +0.012). A detectability audit on 582 pairs gave 0.6431 versus 0.6459 sources MAE. Calibration recovered a planted 10 m effect in 112 of 200 trials.

The tag counts detected clicks without identifying senders or establishing within-minute order. The result does not exclude a response. Test on new paired tags with verified arrivals, movement and independent detection coverage.
