# Joint matches disappear 150 ms earlier

All 232 tracks had complete peak measurements on both panels. The shifted control issued **zero decisions** with or without the reference. All 22 correct choices and 14 errors disappeared together. An independent intersection of the directional match sets found zero shifted candidates passing both inequalities even before requiring uniqueness.

| Ocean | Eligible | Original issued | Correct | Wrong | Hidden accepts | Shifted issued, full / hidden |
|---|---:|---:|---:|---:|---:|---:|
| Atlantic | 181 | 22 (12.2%) | 13 | 9 | 42 | 0 / 0 |
| Pacific | 51 | 14 (27.5%) | 9 | 5 | 8 | 0 / 0 |
| Both | 232 | 36 (15.5%) | 22 | 14 | 50 | 0 / 0 |

Original counts reproduce the [joint result](joint.csv). Both oceans meet the [planned contrast](noise-plan.md) in correct choices per eligible track. Shifted precision is undefined. With the reference hidden, the original still issued 50/232 false matches.

The [#3412 code](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/pipeline.py#L519-L532) reruns the same peak estimator on the same recordings with all four sets of windows moved 150 ms earlier. Those windows may include other signals. This checks sensitivity to placement around arrivals. It cannot separate track-specific information from features common to many clicks or identify a source.

[Code](noise.py) · [Paired counts](noise.csv). Run `python3 -IB experiments/ipi-rivals/noise.py "$TABLE"` on [@rskvazh's pinned table](plan.md).
