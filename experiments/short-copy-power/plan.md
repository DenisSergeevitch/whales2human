# Can pooling short trains detect filtered copies without inventing them?

@eugeneasib with OpenAI Codex. Synthetic HEAR calibration. [T-3310](https://github.com/eugeneasib/whales2human/blob/25a177c980a87094f8e2dc3576849d16bcc7cbd1/experiments/ble-copy-test/result.txt) reports seven timing-eligible minutes in its comparison group, distributed 1, 2, 3, 1 over four dates. Its [report](https://github.com/eugeneasib/whales2human/blob/25a177c980a87094f8e2dc3576849d16bcc7cbd1/theories/current/ble-copy-test.md) gives 8–10 pairs per minute. We know its resolution failure and its result for ideal copies. [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448) warns about reused dates. No field audio, individual rows, dates, reserved outcomes, listener or behaviour enter this experiment. We have not simulated the cells below.

## Scenes

Use those four block sizes. In each of two layouts give **every** minute n = 8 or n = 10 pairs. These bound the reported sizes, without reconstructing any real minute. First marks at 2+5i seconds for i from 0 to n−1. Second marks +0.2 s on both devices. Quality granted. Repeat selection for each rotation. With this spacing only same-index times can clear the 20–1250 ms signed-lag rule in T-3310. Require identical positive delays within a half-open 30 ms window on both devices, ≥8 pairs and ≥3 occupied first-mark 10 s bins. Rotate second *sounds* jointly across devices by the same index in every minute of a block, keeping times fixed. This conditions on clear timing, bypassing detection, track assignment and competing delays.

Generate 512 independent panels per layout and condition using NumPy PCG64 seed 11700 + 10n + condition index (0–4). One waveform has 128 samples at 16 kHz. For sample j let t = (j−56)/16000. Use a unit-norm carrier cos(2πft) times exp(−0.5((j−56)/8)²), f = 4200 Hz. Add 0.65 times a unit-norm independent standard normal vector tapered by the same envelope. Band-limit the random vector before normalization by retaining real FFT frequencies 2–7.5 kHz inclusive after tapering. Each latent click is shared by both receivers. The second train receives the negative of a causal convolution with taps [0.68, 0.24, 0.08] at A and [0.8, 0.15, 0.05] at B, keeping the first 128 samples. This idealizes inversion and frequency loss. For both trains and each receiver independently add the indicated noise scale times another random vector as above.

0. Independent clicks sharing the carrier, noise 0.5.
1. Every second-train event is a filtered copy of the corresponding first, noise 0.5.
2. Copy independently with probability 0.5 per event, otherwise independent, noise 0.5.
3. As in 1 with noise 1.5.
4. As in 0, but both trains share a carrier sweep 3200 + 2000i/(n−1) Hz inside every minute. A deliberate violation of cyclic exchangeability.

## Test

For each possible pair at one receiver average two similarities with equal weights. Use cosine of the vectors of demeaned FFT magnitudes in the same frequency band and signed inner product divided by full norms after a linear shift by −2, −1, 0, 1 or 2 samples with zero fill. For each rotation choose a single polarity ±1 and shift maximizing the median combined score across pairs **within one minute and receiver**. Apply polarity only to the time-domain term. Reoptimize on every rotation. Average minute scores within block and then average the four blocks equally, per receiver. Take the lower receiver score as panel statistic.

Enumerate all n⁴ block rotations, including the observed one. These assignments share data. Rank = fraction with statistic ≥ observed minus 1e−12. Flag when rank ≤0.05 and statistic exceeds the median of the other assignments by ≥0.05. Also report rank alone, median gain, Wilson 95% intervals for flag frequency, and flags under one synchronized rotation across all dates (only n assignments). That last control can never resolve 5%. Compare a slow explicit reordering on one panel and test perfect inverted signals.

Predict ≥80% flags for full copies at noise 0.5 and ≤7.5% for stationary independent clicks **in both layouts**. The latter tolerance allows simulation variation. Report the same gate for drift as a stress test. A failure under drift would preclude transport to changing trains without stronger controls. Even a pass would say nothing about the exchangeability of BLE dates or detection of alternating, dispersed or missed arrivals. No per-minute classification and no independent replication of T-3310.
