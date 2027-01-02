# A one-second posture shift does not restore the fit

Every [planned lookup](clock-plan.md) failed the 1.605 m screen for both pitch signs. The best worst discrepancy was 3.392 m. Even allowing any one series omission, the smallest was 3.203 m. At most 40 of 70 marks passed together.

| Posture lookup shift (s) | Minimum worst error, −sin p (m) | Minimum worst error, +sin p (m) |
|---:|---:|---:|
| −1 | 4.100 | 3.651 |
| −0.1 | 4.144 | 3.770 |
| 0 | 4.182 | 3.695 |
| +0.1 | 4.127 | 3.788 |
| +1 | 3.955 | 3.392 |

[Parent conventions](../attached-source/plan.md) use tag A local time as physical time and an affine conversion for B. [sample.py](../attached-source/sample.py) adds successive intervals to TsTo. We read A posture at nearest 10 Hz index, ties even, zero origin, matching the sample convention in [tools/s06.py](../../tools/s06.py). Positive shifts read later samples. All lookups were finite and before the [estimated detachment](../behaviour-labels/deployments.csv). The shifts leave both clocks, sound times and spline paths fixed. The sensor origin remains an assumption.

Pitch from normalized Aw and tilt-compensated heading from Mw reproduce the published radian fields within 2.3 × 10⁻¹⁶ rad. This verifies the convention only. [#2647](../../discoveries/drifting-posture.md) flags time-varying conversion from tag to body axes, including 090a in the optional repair list. **Post-result check:** reconstructing that conversion as in `turn_of` gives a maximum pairwise change of 2.157° among nominal samples. This measures variation in the published transform, not its absolute error. No repair was applied. A free horizontal rotation and both vertical signs do not establish an anatomical direction.

Run `python3 -IB experiments/body-axis/clock.py INPUT_DIRECTORY` with the [original inputs](plan.md), including [S06 from Jacobs et al.](../../SOURCES.md#s06-depth-and-posture). An optional second argument locates [axis.py](axis.py). Explicit vector norms agreed with dot-product calculations within 10⁻¹⁰ m throughout. [Aggregates](clock.csv) report minima and maximum support separately. Only this fixed construction was tested.
