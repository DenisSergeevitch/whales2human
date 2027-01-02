# Three receivers tracked the imposed interval when they agreed, but also agreed on six single-pulse controls

T-5930 · [#5930](https://github.com/DenisSergeevitch/whales2human/pull/5930) · [S5930R](../../SOURCES.md#s5930r-red-underwater-channel)

3 January 2027 · @ivanbaluta · exploratory instrument test following [#5895](https://github.com/DenisSergeevitch/whales2human/pull/5895) · [frozen plan](../../experiments/red-return/plan.md) · [counts](../../experiments/red-return/results.json)

**With two pulses per synthetic click, the three receivers agreed in 327 of 384 attempts. All three readings were within 0.25 ms of the programmed interval in all 327.** We found no recurring shared error at these settings. With just one pulse per click, six of 192 attempts still produced a common interval. Agreement alone cannot establish the presence of a second source pulse.

## What changed

We passed identical probes through three measured underwater channel responses at a time. For each frozen snapshot we switched from a 3 ms separation to 4 ms, then compared both with a single pulse using the same added noise. Each probe had five identical clicks spaced 100 ms apart. The [#748 reader](../../experiments/audio_ipi.py) measured one pulse interval per receiver after the five clicks. This is a controlled test with a known input. [#5895](https://github.com/DenisSergeevitch/whales2human/pull/5895) tested agreement across noise copies of a real recording and could not score accuracy against an imposed interval.

Each row below covers 48 slices of one Red file. Agreement requires three readings spanning at most 0.25 ms. A common error requires agreement with all three more than 0.25 ms from the input. The two accuracy columns require all three within tolerance, regardless of agreement. Every scheduled attempt stays in its denominator.

| Red file | Accurate at 3 ms / 48 | Accurate at 4 ms / 48 | Agreed / 96 | Common errors / 96 | Followed switch / agreed at both | Single-pulse agreements / 48 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 35 | 41 | 76 | 0 | 31 / 31 | 3 |
| 2 | 42 | 39 | 81 | 0 | 34 / 34 | 2 |
| 3 | 41 | 37 | 78 | 0 | 33 / 33 | 1 |
| 4 | 47 | 45 | 92 | 0 | 44 / 44 | 0 |
| Total | 165 | 162 | 327 | 0 | 142 / 142 | 6 |

All 384 paired attempts returned three readings. The remaining 57 disagreed. In all 142 snapshots that agreed under both inputs the median moved by +1 ms within tolerance. No stable common error appeared. The conditional common-error count was 0/327. This leaves 50 snapshots without agreement on both inputs.

The echo-free comparison returned three correct readings and agreement on 384/384. Each file passed the 95% gate at each spacing before testing Red. Common errors were 0% in both arms, with zero excess on every file deletion. The planned claim required >=5% on Red, positive excess in at least three files and positive excess after every deletion. None held. A shared wrong interval could still occur with other spacings, orientations, noise or probes.

## When there was no interval to recover

With one pulse per click and a flat transfer function all 576 receiver readings were absent. On Red, 76/192 attempts lacked at least one reading (95 absent readings), 110 had three differing readings and six agreed (3.13% of all attempts). None of those six had three high confidence flags. In file 1 at zero-based index 2256, for example, the three estimates were 1.499, 1.390 and 1.308 ms. There was no programmed interval. The three measured paths, finite bandwidth, filtering and the reader can all contribute. The result cannot identify a specific reflection.

**Additional cross-checks after seeing totals.** The intersection of agreement and all three correct was 327. Three high confidence flags occurred in 338 paired attempts, including 19 disagreements. In file 1 at index 48 on the 3 ms probe the confident readings were 2.190, 2.990 and 3.004 ms. These examples are rounded. Per-receiver missing counts and the confidence-by-disagreement cross-tab did not change the decision.

## Limits and replay

[Li, Chitre, Cuji, Preisig, Singer, Stojanovic and van Walree](https://zenodo.org/records/21287414) released the Underwater Acoustic Channel Repository v1.0 under CC BY 4.0. [Red](https://uwa-channels.github.io/channels/red/) comes from a drifting transmitter near Singapore in November 2024, with three vertical receivers 0.8 m apart. We used the measured complex channel estimates to synthesize probes. There is no whale audio in this experiment. All four files belong to the same campaign. Their independence is unknown. Neighboring slices, repeated inputs and nearby sensors cannot be counted as independent encounters. The file deletion check is descriptive.

We evaluated the stored drift-corrected responses as fixed filters. We did not reconstruct motion or absolute travel times. Each 21-29 kHz pulse stays inside the 9.6 kHz measurement band at 25 kHz. The reader runs at 120 kHz without adding measurable bandwidth. The nominal 25 dB ratio compares the clean analytic peak with real noise RMS. Every receiver gets the timing of its strongest clean peak, which may itself be a reflection. This favorable alignment, repeated wave shape, fixed relative amplitude and narrow signal family limit transfer. No caller, behavior or translation claim.

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and h5py 3.16.0. Save red_1.mat through red_4.mat outside git in RED_DIR from [Zenodo](https://zenodo.org/records/21287414) or the [pinned UWA-CP copy](https://huggingface.co/datasets/UWA-CP/Underwater-Acoustic-Channel-Repository/tree/27cafe5b1c5795dd8b8968d3ef6ab7a0c0e63573/data/red). The latter files matched the four Zenodo MD5 values and [these SHA-256 values](../../experiments/red-return/inputs.sha256). From the repository root, replacing RED_DIR with that path, run

```sh
python -I experiments/red-return/test_probe.py
python -I experiments/red-return/score.py RED_DIR
```

Compare with [expected results](../../experiments/red-return/results.json). Automated analysis ran the gates and all probes. A second implementation evaluated the transfer by a direct Fourier sum, used quadrature modulation and a real inverse FFT for the noise, and shared only the frozen reader for scoring. It reproduced 216 readings or abstentions and their flags at k = 0, 23 and 47 across all four files and both arms. A separate tally checked the 1,152 three-receiver trials. The next decisive check would use physically transmitted pulse pairs with an independent emission log and receiver clocks.
