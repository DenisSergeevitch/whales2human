# A fixed tag-frame direction passes all 70 pressure strips

The [forward-axis failure](free.md) does not extend to every fixed direction. At tag-frame longitude −19.5° and latitude 24° the unit vector is approximately (0.86114585, −0.30494774, 0.40673664). With either nearest pressure or all pressure samples, the smallest slack in the 70 vertical dot-product strips is 0.364659. The independent [outer-ball formula](cap.py) gives a smallest local spacing cap of 8.411995 m (rounded), above 8.28 m.

## Why the floor suffices here

Write R for simultaneous separation, D for the nominal target plus 1.605 m and β for the angle between separation and the five-metre proxy. The outer distance condition requires

    cos β ≥ (R² + 25 − D²)/(10 R).

Its right side has derivative (1 + (D² − 25)/R²)/10, positive for R ≥ 8.28. For each of the 70 pressure intervals under either convention, every allowed vertical coordinate z has z² ≤ 8.28² − 25. At fixed z, aligning horizontal bearings minimizes distance. Reducing R to 8.28 then decreases horizontal separation toward the proxy's horizontal length, which is at most five. Thus the floor gives the most permissive test even accounting for elevation.

At the floor, expand the possible separation elevations by the allowed β, clipping to ±90°. The sine of the proxy elevation is the dot product of the fixed unit vector with normalized Aw. The [planned search](strip-plan.md) found the witness on the first grid. Direct substitution verifies positive slack without requiring a grid uncertainty allowance.

This check permits a separate receiver bearing at every mark, uses only the outer distance inequality and ignores acceleration. It gives no trajectory, anatomical calibration or attribution. The [same March 31 data and credits](README.md#replay) apply, including Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2 Aw at the nearest nominal A sample. Run `python -IB experiments/body-axis/strip.py INPUT_DIR`.
