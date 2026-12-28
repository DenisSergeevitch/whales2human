# Could a common prey layer predict two independent hunters?

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory simulation on one spent tag

[T-444](https://github.com/DenisSergeevitch/whales2human/pull/444) studied structure in solitary hunting. [T-3365](https://github.com/DenisSergeevitch/whales2human/pull/3365) compared timing in paired runs with the listener's own history. [T-3404](https://github.com/DenisSergeevitch/whales2human/pull/3404) considered the other tag's recent buzz timing and movement. Here the question is whether an **already completed** rapid series by one hunter can improve prediction of the timing and depth of another hunter's next acceleration when neither reacts. Construct a rival from measured echo annotations and compare it to a planted reaction.

Known before this plan are prior results, file schemas, pressure scale concerns in [this audit](../azores-depth-scale/plan.md), archive availability and input digests. No new depth profile or simulation scores have been computed. The 27 dives are from a single deployment. No second animal or social response is recorded for this comparison.

## Build a distribution of depths at marked returns

[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces) · Tønnesen, Oliveira, Johnson and Madsen (2020), [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg) via [Zenodo 3981161](https://zenodo.org/records/3981161), CC0 1.0. Check the three sw17_196a files against these SHA-256 values.

| File | Digest |
|---|---|
| sw17_196a_data.mat | `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004` |
| sw17_196a_dive.mat | `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` |
| sw17_196a_echo.mat | `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf` |

Align the 27 entries of diving, whale and echo in release order. Use 25 Hz depth_data from dive_start, linearly interpolate between finite samples without extrapolation. Take the first row of each native two-dimensional three-column echo.prey array only. Count rejected cells by stage. Require a finite positive delay, finite emission time, a unique match to CLclean within 1 ms, that clean click in CLreg, and the credited emission time plus delay strictly between that click plus 1 ms and its immediate clean successor minus 1 ms. Use the interpolated tag depth at the matching click. Do not use echo delay as vertical distance. One sensitivity count per distinct matched click suppresses duplicate starts, a second divides counts in each bin by the number of regular clicks there. The first sensitivity is a duplicate audit, the second changes the sampling weights.

Use depths in [150, 900) in the release's pressure units, ten 75 m bands subdivided into three 25 m bins. Let Z be the midpoint of a coarse band and L the center of a fine bin. Keep bands with ≥10 valid starts in ≥2 fine bins. Drop bands lacking a second eligible band at least 150 m away. Report totals per stage and band and the number of contributing dives. Stop if no usable pair. The primary distribution weights fine bins by the count of valid trace starts. The exposure sensitivity weights them by starts per regular click, with empty bins receiving zero weight. These are proxies for where a tag had marked returns. Neither is a prey-density estimate. The field of view, timing and annotations all limit which objects enter.

## Simulate one forecast per independent scene

Each scene represents two hunters either descending or ascending in the same direction P (+1 down or −1 up, equally likely). Sample B's Z and L jointly from the empirical weights. The distance Q to Z along the path is 45 or 60 m with equal probability. Current depth is Z−P Q. Treat these phase variables and the coarse band as available before the forecast. In the shared condition A has the same Z and L. In the separate condition independently draw A's band and bin from the same weights conditional only on |Z_A−Z_B| ≥150 m. Draw a completed A series indicator X with probability 0.75, 0.45 or 0.15 as P(L_A−Z_A) is −25, 0 or +25 m. This encodes earlier hunting when the layer is encountered sooner.

For both conditions compute time in seconds and depth in nominal metres of B's next rapid series. With response strength R=0 or 1 use

```
T = (Q + P (L_B−Z_B)) / 1.5 + U(−3,3) − 4 R X
D = L_B + P [U(−4.5,4.5) − 6 R X]
```

The two uniform errors and A's draw are independent conditional on the scene. No path from X to B when R=0. The +response comparison moves the event four seconds earlier and six metres back along the path. All speeds, binning, probabilities, errors and effects are design choices. This is a joint distribution of forecast outcomes, without simulating individual acoustic paths or claiming measured acceleration rates.

## Keep training and test scenes distinct

For each weighting and each of 100 independent repetitions generate 32,768 training scenes and 16,384 test scenes. Use NumPy default_rng with SeedSequence([13500, weighting index 0 or 1, repetition 0 through 99]). Within each repetition draw all scenes together in train-then-test order. Reuse B, its errors and the same random number for X across conditions and response settings. Compare cell means with and without an extra split on X.

1. Own motion and coarse layer, grouped by Z_B, P, Q.
2. Add the exact local position L_B.
3. As an imperfect sensor, replace L_B in both models of comparison 2 with an independent draw conditional on Z_B in 25% of scenes, chosen before outcomes. Keep the actual layer for the other 75%. X stays unchanged.

If an unsplit cell lacks training examples, use its coarse forecast, with the training grand mean as last fallback. If either split has fewer than five examples use the unsplit result for both, counting fallbacks. Use root mean square error on test scenes only. Gain is unsplit minus split, positive favoring access to X. Report median losses, median gains, 5th and 95th percentiles of gains over repetitions, fraction positive and fallback fractions. These are simulation fluctuations conditional on the tag profile.

A material signal in this exercise requires median gains ≥0.25 s and ≥0.375 m with positive gains in each endpoint in ≥90 of 100 repetitions. These thresholds correspond to 1/16 of the planted shifts. Require the shared null to pass in comparison 1, the separate null to fail there, both nulls to fail with exact layer adjustment and both planted effects to pass after exact adjustment to call this an informative demonstration. Report the noisy-layer condition and sensitivity even when they change that answer. This can establish a need for a shared-environment control in such designs. It cannot attribute or reject a real response.

Run `python -I experiments/prey-layer-control/check.py INPUT_DIR` with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Independently check profile totals, algebra of planted shifts and predictions against direct grouping on a subset. Only code and aggregates.

[The earlier shared-depth test](https://github.com/DenisSergeevitch/whales2human/pull/1401) by @katymyk examined co-drift on the same day. This test uses simulated independent events conditioned on a single empirical depth profile.
