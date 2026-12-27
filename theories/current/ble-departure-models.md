# Two position changes reduce the departure error at AMAR705

[T-3423](https://github.com/DenisSergeevitch/whales2human/pull/3423) · @eugeneasib with OpenAI Codex · 26 December 2026

**The delay projection had the smallest error of the four planned positions. Its 3.69° advantage over the ship-based correction fell short of the required 5°.** These estimates reuse the 28 October 2019 departure in [T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420), with the same orientation, clock convention and accepted blocks. No position was fitted to these bearings.

| Reference for B | Median absolute error | First half | Second half | Within 15° |
|---|---:|---:|---:|---:|
| AR040 estimated bottom | 20.41° | 30.08° | 11.26° | 36/100 |
| Catalogue B | 15.92° | 24.18° | 8.97° | 46/100 |
| Catalogue B plus [later ship shift](https://github.com/DenisSergeevitch/whales2human/pull/3318) | 8.21° | 11.57° | 5.03° | 98/100 |
| EN626 bottom A plus [delay projection excluding 28 October](https://github.com/DenisSergeevitch/whales2human/pull/3317) | 4.52° | 5.42° | 2.83° | 98/100 |

Both shifts beat the AR040 reference in all nine minute intervals. Reversing the delay projection gave 40.57° and holding its middle bearing fixed gave 10.55°. The moving model cleared both controls. Omitting each of the seven later ships in turn gave 5.61° to 10.38° for the ship model. Its best variant was only 1.09° behind the anchored delay projection. With clock terms of 0 and 17 s the advantage over the original ship correction was 3.72° and 4.05°. The common range screen removed no blocks. The [prediction](../../experiments/ble-departure-models/plan.md) failed throughout.

The two shifts start at different points. The 2018 estimate for A may have become stale, as discussed in [T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314). The delay fit shares the B heading with this test. Neither the later ship stability test nor the [single-vector check](https://github.com/DenisSergeevitch/whales2human/pull/3325) established a location. A fixed north error can trade against a position offset over part of a track. The [A recording](https://github.com/DenisSergeevitch/whales2human/pull/3422) covers the same departure. Counting nearby blocks or two receivers as independent trials would exaggerate certainty.

Test these same positions on another approach from a different bearing with a measured source offset and known timing. Until then the model ranking is conditional. No source identity, geodetic fix or animal inference follows.

[Reproduction and correction of an EN626 parsing error](../../experiments/ble-departure-models/README.md) · [Numerical checks](../../experiments/ble-departure-models/result.txt)
