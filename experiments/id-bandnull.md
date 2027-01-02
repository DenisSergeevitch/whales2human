# Timing alone distinguishes the matched stereo alternatives

The opposite half of the same coda is **closer in time in all 1,848 directions** on the 231 [matched pairs](id-audiobackground.md), including all 224 directions in the fixed 28-pair subset. The minimum difference in absolute mean-center separation is 2.019 seconds. This clock uses reconstructed S19A crop origins for diagnosis. Spectral retrieval has no timestamp input. The [geometry](id-bandnull-geometry.csv) leaves no example with comparably close rival timing.

Overlap is a different issue. The smallest nominal gap between rival stereo files is 164 ms, above the inherited 10 ms combined timing allowance. For both views the 88-sample windows on opposite parities remain disjoint with 11 extra output samples per edge covering the default resampling filter. Each selected center is also separated from every selected shifted window within the clip. This does not exclude echoes or unmarked events. All clips come from sw061b on March 2, 2015.

## Which of two wrong alternatives is closer spectrally?

For every triangle of mutually admissible pairs, rotate the query among the three clips. Compare opposite channel and parity on the two **other** codas. The [planned](id-bandnull-plan.md) contrast asks whether six log bands favor the temporally nearer rival. Two of 3,924 directions lack a clear time ordering under the 20 ms guard. Average retained directions per triangle, triangles per episode and the six episodes equally.

| Support | Triangles | Directions | Pulse | Pulse after dropping one episode | Earlier | Earlier after dropping one episode |
|---|---:|---:|---:|---:|---:|---:|
| All |327|3,922|57.02%|54.05–58.07%|51.99%|51.33–52.80%|
| No crop component reused |18|216|48.96%|46.67–52.08%|52.57%|48.92–53.92%|

The nearer-rival preference fails the disjoint-support check. Just two to five selected triangles represent each episode. This single greedy subset changes the sample as well as reuse. A weak trend between separate crops cannot exclude strong dependence within a coda. The earlier cut shifts all windows together, leaving relative timing unchanged. To separate shared recording effects from cross-channel repeatability, test simultaneous independent receivers with matched temporal separation on another deployment.

## Replay

[Code](id_bandnull.py) · [Triangles](id-bandnull-triangles.csv) · [Omissions](id-bandnull-summary.csv). The implementation independently groups FFT bins 4 through 39 into six bands. Post-score comparison reproduced all 462 pulse and earlier per-pair spectral rates from the concurrent bandstereo replay. Source timing follows [audiopauses](id-audiopauses.md), pulse and early cuts follow [finechannel](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id-finechannel.md) and the frozen [bandstereo plan](id-bandstereo-plan.md). Use local [S07](../SOURCES.md#s07-wham-clips) and [S19A](../SOURCES.md#s19a-retagged-deployment) inputs as in audiopauses, Python with NumPy and SciPy. Credit to the Dominica Sperm Whale Project, Sharma et al., Paradise et al. and Assayag et al. T-2535, @alitsvin with Codex.

```sh
python3 -IB experiments/id_bandnull.py ../inputs
```

[Maximum disjoint selections](id-bandnull-pack.md) fit 22 triangles. The nearer rival wins between 37.62% and 80.21% across these selections.

[Overlapping codas](id-bandnull-overlap.md) offer four pairs with comparable timing among 25 with detections. All four differ in rhythm class and click count.

[Two May tags](id-bandnull-may.md) yield 20 strict links but no time-matched rival at the same click position across 4,458 opportunities.
