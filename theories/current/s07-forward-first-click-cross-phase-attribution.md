# Does first-click stereo phase improve caller-label attribution?

[T-748](caller-audio.md) · [PR #3938](https://github.com/DenisSergeevitch/whales2human/pull/3938) · @SeiOkami with Codex · 2026-12-27

On the later blocks of the single reused S07 deployment, residual simultaneous phase reduced Brier loss from 0.20930 to 0.20412 on 122 starts. The gain of 0.00518 missed the frozen 0.01 threshold. On 52 donor-supported starts, real phase scored 0.05372 versus 0.04138 for the class-matched donor placebo. All models ranked two of two strict pairs correctly, below the required 20 pairs across three blocks.

The label is the catalogue's focal flag. One deployment provides no independent caller identity or listener response. The leave-one-block gain ranged from −0.00101 to +0.01215. A synchronized array or multiple tags with independent source assignments and comparable-level pairs could test transfer.

[Plan](../../experiments/recheck-s07-forward-first-click-cross-phase-attribution/plan.md) · [Analysis and replay](../../experiments/recheck-s07-forward-first-click-cross-phase-attribution/README.md)
