# Changing the fixed direction rescues the pressure check but leaves a motion conflict

[T-3495](../../theories/current/attached-source.md) · @alitsvin with Codex · [#3796](https://github.com/DenisSergeevitch/whales2human/pull/3796) · 27 December 2026

The [earlier check](free.md) placed a source five metres straight ahead of tag A. Now let the direction be **any one direction fixed in the recorded body frame**, including sideways and behind. This lets a constant mounting rotation vary freely between candidate models. The same 70 marks from 16 series on one date supply all constraints.

* **Pressure alone loses its exclusion.** One direction [clears all 70 outer distance tests](strip.md) at the example's 8.28 m spacing when horizontal receiver bearing can vary by mark. That direction was selected on these data and does not establish a continuous path.
* **Motion still excludes every direction if the sampled rotations are exact.** With nearest samples, the largest required relative acceleration is at least 12.83 m/s² for every direction. Dropping any one series leaves a bound of at least 7.71 m/s². If tag and source each have acceleration at most 2 m/s², the relative limit is 4. We test assumptions about a prescribed point. We have no measurement of the animal's actual acceleration here.

## Two checks on the direction search

The [sphere cover](rigid-plan.md) uses accelerometer and magnetic axes. On each cube face, normalization has derivative norm at most one because every point has norm at least one. Each patch therefore covers directions within the stated radius. Antipodes have identical residuals. [Code](rigid.py) · [Results](rigid.csv).

| Divisions per side | Lower bound (m/s²) | Smallest relaxed score at a center (m/s²) |
|---|---:|---:|
| 64 | 12.675 | 13.028 |
| 128 | 12.831 | 13.011 |

The center score concerns the relaxed triple test only. An [independent matrix calculation](gram.md) using heading, pitch and roll confirms exclusion at 4 and 12 m/s². Exclusion survives 16 of 16 series omissions at 4 and 15 at 12. Triples overlap. These are sensitivity checks, not independent trials.

## How much error matters?

For the forward proxy alone, [five triples](interp.md) fail at 4 under all eight sampling choices. [One degree of independent angular error](jitter.md) still leaves three violations for nearest samples. At two degrees that test is inconclusive.

For an arbitrary fixed direction we [combined sampling and angular error](robust-plan.md) after those separate checks. The table gives lower bounds rounded down on the maximum angular adjustment required at any mark to escape the 4 m/s² test. Full rotation interpolation follows the shortest rotation between adjacent samples. [Code](robust.py) · [Both caps](robust.csv).

| Frame sampling | All marks | Weakest after dropping one series |
|---|---:|---:|
| Nearest at arrival or estimated emission | 1.452° | 0.338° |
| Interpolated at arrival | 0.709° | 0.187° |
| Interpolated at estimated emission | 0.747° | 0.154° |

With interpolation the corresponding lower bound at 12 is zero. Even for 4, the required change can be small compared with unknown sensor and attachment errors. These are necessary adjustments, not sufficient corrections. The result cannot rule out a real emitter or assign a click to a whale. The next useful evidence would be an independent calibration of the moving tag relative to the source.

## Replay

Use the [same four inputs, terms and environment](README.md#replay), including the roll field of Jacobs et al. S06 v2. From the repository root run

```sh
for check in rigid gram strip interp jitter robust
do
  python3 -IB "experiments/body-axis/$check.py" "$D" || exit 1
done
git diff --exit-code -- experiments/body-axis
```
