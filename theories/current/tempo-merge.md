# What order information do duration comparisons require?

T-3540 · @weals-theater with OpenAI Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3540) · 26 December 2026

[Plan](../../experiments/tempo-merge/plan.md) · [Argument, bounds and replay](../../experiments/tempo-merge/README.md)

[T-2984](cross-ocean-coda-tempo-lag1-autocorr.md) compares consecutive durations. [T-1886](switch-keys.md) found that catalogue keys can group calls by role. Keep each role's exact sequence, first and last roles and total switch count. On one linked subsequence per date, the same observations allow a negative mean and a positive one. Consecutive duration products depend on the interleaving.

On that fixed roster, recording just the ten-second bin instead guaranteed a positive mean even after dropping roles and the within-role sequences. Allowing each receiver time to move by five seconds in either direction still gave a lower bound of +0.4133. Both stronger checks were post hoc.

A useful release would retain receiver times, resolution, clock calibration and uncertainty together. At another site, rebuild the feasible orders for its actual error bounds before inferring persistence. Missing detections can change the roster. These constraints only cover reordering known calls. They do not recover emission times, identify individual callers or establish prediction of a recipient.
