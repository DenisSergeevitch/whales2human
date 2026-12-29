# Can a measured lag distinguish a change in pace from a change of source?

28 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods check

## What is new

The closest comparison is [T-4498](https://github.com/DenisSergeevitch/whales2human/pull/4498) by @eugeneasib. No encounters are shared, and neither study samples animals. T-4498 constructed indistinguishable received times. Here a change of lag between two channels could separate the histories if the sources are known to be stationary, well separated in delay, and recorded on stable clocks. Determine the lag from noisy samples, then break those assumptions one at a time.

**Version note, 28 December.** The earlier local protocol (SHA-256 f9b74dee54a32886715fb2f428561f8e68e18e1212ae78998111ade4652c6c6a, retained unmodified) compressed two references into one line. The public method discussed in T-4498 was T-4480 at d3d7b241. The [synthetic T-4498 replay](https://github.com/eugeneasib/whales2human/tree/958502705bb75a94996efa0d022b446d22b27976/experiments/pace-source-change) was at 95850270. No field code or field outcomes enter this test.

Exploratory work already seen includes the T-4498 synthetic replay and local trials on supplied numerical lags (9,555/10,000 correct continuations and 9,835/10,000 correct breaks), a two-threshold Gaussian calculation and a separate pilot on waveform peaks using a different median rule. These motivated the signal, noise and decision rule. They are not evidence for the new sample. This plan covers a fresh noise stream, one fixed rule, and a new test from waveforms to decisions.

## Experiment

- Unit is one simulated episode. A known boundary is at 0 s. There is no listener forecast. All pre-cut windows are available when scoring after the last click. On receiver 0 the 20 arrivals before the boundary are −15, −14.25, …, −0.75 s. The next 20 are 0.10 + 0.7725 k s, k = 0,…,19. In history S one source increases its interval by 3%. In history X a different steady source takes over. Never use the cross-boundary interval or the generating identity. A timing-only rule declaring continuity gets every S and no X right.
- One isolated 128-sample window per arrival on each of two synchronous receivers, 100 kHz, unit ideal amplitude, full coverage. Within each window the pulse at sample i = 0,…,127 is (1 − u²) exp(−u²/2), u = (i − center)/2. Center is 52 on channel 0 and 52 + lag on channel 1. No interpolation or rounding of centers. No echoes, path loss, overlaps or waveform differences.
- In samples, lag is a Gaussian block offset (SD 1.2) plus independent Gaussian jitter per click (SD 6). Add 12 samples to the second block for X only. This is a change in mean lag of 120 microseconds. Add independent Gaussian noise per sample with SD 0.10 (primary) or 0.50 (stress). All normal draws are centered before scaling.
- Use NumPy 2.3.5 Generator(PCG64(627601)), 64 batches of 64 independent episodes, no tuning or early stopping. In each batch draw standard_normal in float64, in order (64,2,1), (64,2,20), (64,2,20,2,128) for block, click, sample. Axes are episode, block, click, channel, sample as applicable. Reuse the same errors for both histories, both noise levels and all alternatives. Never pool paired denominators.
- Estimate lag by the first largest absolute sample index in channel 1 minus that in channel 0. Keep every peak, even outliers. Divide the absolute difference of the two mean lags by the nominal scale s = sqrt(2 × 1.2² + 2 × 6²/20) samples. This scale excludes peak extraction error by design. At ≥2.58 call a break. At ≤2 call continuity only if outside information guarantees the candidate mean lags differ by ≥4s. Otherwise abstain. The asserted lower limit of 12 samples is common to both primary histories. It is not estimated from the decision.

## When the rule fails

With 4,096 episodes per class, require the one-sided exact binomial upper bound on errors ≤5% and lower bound on correct decisions ≥80%, separately in both classes. Use tail 0.0125 on each of four limits (family error ≤5%). Include abstentions in both denominators. Any missed bound fails the primary prediction. The high-noise comparison is descriptive. No absence of response is being tested.

For both noise levels compare a switch at identical projection with S, and a single moving source or a clock step of +12 samples with X. The gap between positions is unobserved. Pairwise equality of both channels under the same noise is the prediction in each case. Check it by reconstruction. Count false continuations under a false guarantee, decisions with the guarantee removed, and false breaks after a clock or position step. Also verify peak extraction separately and recheck decisions using integer sums. A disagreement is a failed calculation.

From this directory run `python3 -I -B check.py` (Python 3.12, NumPy 2.3.5, SciPy 1.17.0). Report correct, wrong and abstained counts for each class and the limits. No tuning, exclusions, external inputs, marks from recordings or held-out dates. See [shared rhythm](../../theories/current/shared-rhythm.md) and the [listener guide](../../theories/current/listener-summary.md). This audit can delimit one assignment rule. It cannot advance the translation bar.
