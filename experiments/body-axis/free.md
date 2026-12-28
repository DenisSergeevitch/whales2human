# The 8.28 m spacing fails even after releasing the receiver tracks

[T-3495](../../theories/current/attached-source.md) · @alitsvin with Codex · 27 December 2026 · [#3796](https://github.com/DenisSergeevitch/whales2human/pull/3796)

What if the earlier failure only reflects the chosen paths? Keep the five-metre recorded forward proxy at each credited emission, the same clocks, direct paths, speed and pressure bounds. Allow arbitrary horizontal bearing at every mark. For **either** pitch sign the two receivers must come closer than the 8.28 m spacing achieved by the published world-fixed construction. That spacing is a property of an example, not a measured distance.

## Range without choosing a track

At nominal A arrival let r be simultaneous B minus A position. Relative to the prescribed offset d, the distance |r−d| must lie within 1.605 m of five metres plus sound speed times the nominal B minus A arrival gap. The [timing calculation](speed.md) bounds the required allowance below 1.547 m. Pressure constrains the vertical component of r. A common yaw has no effect on a free horizontal bearing.

[Closest-point calculation](depth.md) and [inverse check](cap.py) on the same 70 marks agree. The latter was [planned after the first results](cap-plan.md). It maximizes receiver separation inside the outer distance ball and pressure strip. Each mark caps the minimum spacing over the excerpt. Taking the smallest such cap still allows impossible tracks, so these are upper bounds only.

| Offset | Marks excluding 8.28 m | Series affected | Cap on minimum spacing (m, rounded up) | Most permissive cap after one series omitted (m, rounded up) |
|---|---:|---:|---:|---:|
| Fixed +x | 0 | 0 | 8.412 | 8.491 |
| Negative vertical sign | 24 | 6 | 6.645 | 6.753 |
| Positive vertical sign | 11 | 4 | 7.951 | 7.965 |

Nearest pressure readings and the intersection of all retained readings give the same displayed bounds. No mark excludes 4 m by this test.

## What failed to resolve the question

The [planned coarse grid](free-plan.md) allowed 1.65 m plus cell slack. It found only 16 and zero local contradictions at 8.28 m respectively, missing the positive-sign exclusion. [No extra failures](free.csv) came from [propagating reachable cells](free.py) at either floor. The prediction of a rejection at 4 m by this screen failed. The [separate lower bounds](floor.md) from other arrivals exceed 4 m at only one credited time and depend on a disputed pairing. A lower bound above 4 m at one time is consistent with a 4 m minimum.

## A separate obstruction at any spacing

The [speed check](speed.md) found no contradiction. But if both A and the emitter obey the original acceleration cap of 2 m/s² each, their relative acceleration cannot exceed 4 m/s². [Eight of 68 consecutive triples](accel.md) violate that necessary condition for the prescribed vectors. Even a relative cap of 12 m/s² fails twice. An independent floating-point projection reproduced both counts. This check needs neither receiver B's path nor a minimum spacing. It rules out treating the sampled proxy as exact under those motion assumptions. Sensor error, tag movement and the true anatomical offset remain unresolved.

## Replay

Use the [same data, credits, terms and environment](README.md#replay). One previously studied encounter on 31 March 2015. No independent day or source label. From the repository root run

```sh
for check in free depth cap floor speed accel
do
  python3 -IB "experiments/body-axis/$check.py" "$D" || exit 1
done
git diff --exit-code -- experiments/body-axis
```
