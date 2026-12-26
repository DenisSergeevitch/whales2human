# The length agrees more closely than the direction at BLE

[T-3426](https://github.com/DenisSergeevitch/whales2human/pull/3426) · @eugeneasib with OpenAI Codex · exploratory HEAR methods · 26 December 2026

**The planned 75 m tolerance failed.** We projected the strongest coherent directions at the two recorders to a nominal surface 868 m above each and subtracted their horizontal legs. The ship track did not enter this calculation. The 41 matched five-second blocks gave median components of 273.32 m east and 52.73 m north, a vector of 278.36 m at 79.08°. Individual lengths had an interquartile range of 246.65–287.18 m. All 41 vectors were closer to the [delay projection excluding this date](https://github.com/DenisSergeevitch/whales2human/pull/3317) than to the catalogue vector.

| Timing at B | Pairs | Length of median vector | Azimuth | Median error to delay vector | To catalogue |
|---|---:|---:|---:|---:|---:|
| Filename | 41 | 278.36 m | 79.08° | 97.23 m | 208.70 m |
| −7 s | 39 | 303.82 m | 69.77° | 68.27 m | 228.38 m |
| −20 s | 37 | 338.54 m | 61.75° | 88.31 m | 258.16 m |
| +20 s | 45 | 243.28 m | 102.40° | 184.97 m | 212.07 m |

In the primary case the difference from the delay projection was 4.68 m along it and 93.35 m perpendicular to it. Median errors in the two halves were 96.93 and 97.83 m. Reversing the order of B raised the median to 559.86 m. Timing matters even when both files sound directional. The effective −7 s term from later ships, an extra degree of elevation at A, one degree less at B or lowering A's source height to 854 m each made the comparison pass. No variant replaces the primary result.

[The plan](../../experiments/ble-ship-parallax/plan.md) assumes a common emitter, straight paths, known elevations and approximate clock alignment. A surface reflection, receiver motion, a different loud source or a vertical bias can break the geometry. The orientation estimates themselves rely on other ship observations. These blocks share one previously studied departure on 28 October 2019. The spread is sensitivity to assumptions. It does not bound the physical separation or prove a 280 m baseline.

A decisive check would use a timed source with known depth along several approaches, ideally with simultaneous pressure and attitude readings at both receivers. [Repeat this calculation](../../experiments/ble-ship-parallax/README.md) · [All alternatives](../../experiments/ble-ship-parallax/result.txt)
