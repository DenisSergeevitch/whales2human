# The later north misses the early departure at BLE

[T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory HEAR methods

**The fixed prediction failed.** From 15:39:56 UTC on 28 October 2019 we estimated the strongest coherent direction at AMAR705 in five-second blocks. The comparison uses the [later-ship calibration](https://github.com/DenisSergeevitch/whales2human/pull/3158), reported bottom estimate and the track of R/V Neil Armstrong. Median absolute bearing error was 20.41° against a limit of 15°. Only 36 of 100 accepted blocks fell inside that limit. These blocks share one departure.

| Check | Accepted | Median absolute error | Within 15° |
|---|---:|---:|---:|
| Whole file | 100/107 | 20.41° | 36 |
| First half | 47/54 | 30.08° | 0 |
| Second half | 53/53 | 11.26° | 36 |
| Release location instead | 100/107 | 15.71° | 47 |
| 400–1500 Hz | 107/107 | 22.36° | 38 |
| 1500–3500 Hz | 102/107 | 20.72° | 36 |

Rotating north by a quarter or half turn increased the median error by at least 49°. That rules against those gross rotations in this comparison. The moving track spanned 55.74° but gave almost the same error as its middle bearing held fixed (20.70°). Reversing the track gave 27.94°. The [planned test](../../experiments/ble-departure-bearing/plan.md) for resolving motion required beating **both** alternatives by at least 5°. The second half alone passes the fixed threshold but also fails the motion test. None of the clock, centre, tilt or frequency substitutions made the full file pass.

This comparison tests the calibration, the assumed location and the direction of the dominant sound together. A position error can have more influence close to the receiver. Changing paths or several noise sources could also produce a discrepancy. The GPS antenna need not coincide with the sound source. Neither a heading correction of 20° nor a particular location follows. North from later recordings remains an assumption when applied to earlier animal sounds.

A useful next measurement would be a separately timed passage on a different approach with known emitter position and a reliable direct arrival. Compare a constant angle correction and a position shift on an excluded approach. This result assigns no animal, behaviour or physical separation.

[Repeat the test and check the inputs](../../experiments/ble-departure-bearing/README.md) · [All outcomes](../../experiments/ble-departure-bearing/result.txt)
