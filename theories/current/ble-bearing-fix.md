# Similar BLE lengths can come from very different fits

[T-3433](https://github.com/DenisSergeevitch/whales2human/pull/3433) · 26 December 2026 · @eugeneasib with OpenAI Codex · exploratory HEAR methods

**The main fit gave 278.02 m at 74.65° from A to B. Reversing the vessel trajectory within each recording still gave 273.77 m.** A length near 280 m is a weak discriminator on this departure. Reversal produced much worse angles and implausible heights.

Using all four recordings from 28 October 2019, we intersected sound lines separately at each receiver. No absolute receiver location, spacing or depth was prescribed. We kept 154 of 166 five-second blocks at A and 159 of 166 at B. Two of B's accepted lines pointed away from the fitted source. The horizontal components were 268.10 m east and 73.61 m north. The difference from the [delay projection excluding 28 October](https://github.com/DenisSergeevitch/whales2human/pull/3317) was 73.51 m, inside the planned 75 m tolerance by only 1.49 m. The catalogue vector missed by 203.77 m.

| Fit | Length | Bearing | Effective height A | Effective height B | Change in vector |
|---|---:|---:|---:|---:|---:|
| Equal file weights | 278.02 m | 74.65° | 924.06 m | 836.29 m | — |
| First halves | 244.97 m | 79.78° | 906.06 m | 695.37 m | 40.47 m |
| Second halves | 294.60 m | 71.33° | 939.94 m | 926.07 m | 23.44 m |
| Equal block weights | 284.01 m | 76.68° | 937.45 m | 836.58 m | 11.64 m |
| Trim largest residuals | 301.71 m | 70.25° | 932.65 m | 919.01 m | 32.48 m |
| Reversed positions | 273.77 m | 72.11° | 1051.40 m | 553.89 m | 12.94 m |

The primary joint prediction passed. Both half fits also passed the separate stability rule. Each changed the vector by less than 50 m and the worst angular median on the opposite half was 8.59°. Yet the two estimates of B's height differed by 230.70 m. The first-half fit alone failed the full joint criteria. Even the full fit implies a height difference of about 88 m, much larger than the 14 m scenarios in [earlier delay checks](https://github.com/DenisSergeevitch/whales2human/pull/3414). These are effective heights to an assumed source plane. They are unsuitable as measured receiver depths.

The joint verdict failed with equal block weights, no quality filter, the old 2 s clock term at A, a different north at A or a 1° change of its elevation in either direction. Changing B's elevation or time as planned retained the pass. In the reversed control the four file median angular errors ranged from 7.38° to 38.96°, compared with 0.60° to 2.73° in the main fit. Relative spacing can be similar even when source-to-receiver lines are wrong.

The [simultaneous-ray calculation](https://github.com/DenisSergeevitch/whales2human/pull/3426) shares the same late sound and calibration. Agreement in length between these two calculations cannot serve as independent replication. A stronger test would require a timed emitter with a known offset, receiver depths and another approach from a different direction. No behavioural conclusion or absolute fix follows.

[Plan](../../experiments/ble-bearing-fix/plan.md) · [Repeat and inspect the checks](../../experiments/ble-bearing-fix/README.md) · [All results](../../experiments/ble-bearing-fix/result.txt)
