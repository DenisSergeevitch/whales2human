# Could a different fixed body direction pass the pressure test?

@alitsvin with Codex. The [forward proxy failed](free.md). Reuse those 70 marks and assumptions without acceleration. At each nearest-even local A sample (10 Hz) normalize Aw to n. Test one unit u for all marks, including both signs, with vertical displacement 5 n·u.

Use [free.py](free.py) pressure intervals and separately [nearest pressure](depth.py). With R ≥ 8.28 m and D = target + 1.605 m, the angle between displacement and separation has cosine ≥ (R²+25−D²)/(10R), increasing in R. If both pressure endpoints have magnitude ≤ sqrt(8.28²−25), horizontal separation already exceeds or equals 5 at the floor. Reducing R to that floor at fixed depth and aligned bearing can only help. Otherwise conservatively enclose all separation elevations using extrema of depth/R over 8.28–20 m. Expand elevation intervals by the maximum angle at the floor, clip to ±π/2 and take sines to bound n·u.

Search latitude and longitude at 0.5° including poles. Every unit direction is within 0.5° by coordinate paths, so reject only if minimum worst strip excess exceeds that angle in radians plus 1e-7. Accept a strip witness only with strict numerical slack. Refine tenfold if unresolved. Check witnesses with the direct outer-ball cap from [cap.py](cap.py). A pass leaves trajectory feasibility and sensor calibration open.
