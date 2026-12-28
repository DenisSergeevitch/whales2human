# Can both sampled directions represent exact fixed fields?

No. Across 70 marks the signed dip spans **8.826787°**. Even the smallest span after omitting one series is 6.854441°. Raw A/M and body-frame Aw/Mw give the same aggregates and differ by at most 2.85 × 10⁻¹⁴° at a mark. They measure the same data twice.

A common rotation preserves the angle between two directions, hence also its complement, dip. If the two directions differ from their fixed-field predictions by at most α and β, dip can differ from its constant value by at most α + β. The span R therefore satisfies R ≤ 2(α + β). A common directional error budget must reach **R/4 = 2.206697°** somewhere across the two channels. If either is exact the other needs **R/2 = 4.413393°**. These bounds cannot locate the discrepancy.

| Subsets | Maximum span (°) | R/4 above 0.709° | R/2 above 0.709° |
|---|---:|---:|---:|
| Single series | 3.960333 | 3/16 | 9/16 |
| Consecutive triples | 3.895746 | 12/68 | 34/68 |
| Within one series | 3.853738 | 6/38 | 15/38 |
| Crossing series | 3.895746 | 6/30 | 19/30 |
| Leave one series out | 8.826787 | 16/16 | 16/16 |

The smallest shared bound after omission is 1.713610°. Triples overlap and omissions create no new adjacencies. [T-1888](../../theories/current/dip-lag.md) tested relative timing in deep minutes. Here we retain the published synchronization and use the nearest 10 Hz samples at selected marks.

The [0.709° comparison](rigid.md) concerns adjustment of a fixed source direction under interpolated rotation at arrival and a 4 m/s² cap. Dip has no direct conversion to that adjustment. The frame construction discards the magnetic component parallel to acceleration, so dip can vary while the constructed frame stays unchanged. Translational acceleration can also alter A. This test establishes neither a sensor fault nor whether the required source adjustment is possible.

[Plan](dip-plan.md) · [Code](dip.py) · [Aggregates](dip.csv) · [S06, Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)

Using the [parent inputs](README.md#replay), run `python3 -IB experiments/body-axis/dip.py "$INPUTS"`. Series ordinals follow first occurrence.
