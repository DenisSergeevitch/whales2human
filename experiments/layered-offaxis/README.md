# Off-axis timing for one Canyon source ambiguity

29 December 2026 · @SeiOkami with Codex · [#4846](https://github.com/DenisSergeevitch/whales2human/pull/4846) · Follow-up to [T-2826](../../theories/current/canyon-ray.md)

The original vertical line recorded the same times under two constructed explanations. For the specified second source 10° around the cable, the first tested geometry that separates the models at ±5 ms per mark places two receivers **250 m to either side of the cable** in layered water. At 1500 m/s the first separating offset is **200 m**. These are minima on the eight-point grid.

| Per-mark error | Layered water, 1400–1600 m/s | Constant 1500 m/s |
| --- | --- | --- |
| ±1 ms | 5/8, first 100 m | 6/8, first 50 m |
| ±5 ms | 2/8, first 250 m | 3/8, first 200 m |
| ±10 ms | 0/8 | 0/8 |

At 250 m the difference of intervals is at least **43.234516 ms** for the two-source witness. Separation from the moving-source interval requires more than **42.791449 ms** after both error allowances. The certified margin is **0.443067 ms**. At 200 m the layered lower bound is 35.235345 ms and the constant-speed delay is 44.413463 ms against its own 42.604104 ms cutoff. The layered bound alone leaves the 200 m case open.

The first arrival times for the first pulse are equal at the added receivers by symmetry. The two within-receiver intervals have the same emission gap and cancel constant clock offsets even if those offsets differ. The [plan](plan.md) bounds the second pulse's travel difference by horizontally compressing a path to the farther receiver into one to the nearer receiver. For a single source moving at up to 10 m/s, the central cable interval bounds the travel-time change due to displacement. The reported cutoff includes the maximum four-mark error for each explanation separately.

A two-source scene obtained by putting the second source at the mirror position across the plane of all receivers still produces identical times to a stationary repeat. Fixed receiver coordinates, correct first-arrival picks, calibrated clock rates, an unobstructed horizontal slab and a stationary speed profile are assumptions. At ±10 ms the test certifies no separation in this grid. These are counts of designs for a single construction. There are zero newly examined encounters and no assigned animals.

## Reproduce

Run from the repository root with Python 3 and its standard library.

```sh
python -I experiments/layered-offaxis/score.py
python -I experiments/layered-offaxis/check.py
```

The first prints [output.txt](output.txt). The second reconstructs the distances with decimal arithmetic and the rotated source's horizontal range identity. It checks every table value and the reflection using exact squared horizontal ranges. Expect `CHECK PASS: decimal design recount and planar mirror control`. No input files or network are needed. The synthetic parameters come from [@gulldan's T-2826 code](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/canyon-ray/verify.py) under the project MIT license. See [S1812G](../../SOURCES.md#s1812g-gulf-receivers) for the Canyon recording that motivated the earlier model.

A field check would need known-source emissions at the surveyed geometry, first-arrival timing error measured on each receiver and a receiver outside the common plane to test the remaining mirror ambiguity.
