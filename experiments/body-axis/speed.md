# The 1.65 m simultaneous allowance covers every credited mark

The [planned check](speed-plan.md) gives a maximum absolute error bound below **1.546446 m** on the 70 marks. This uses the [parent clocks and motion limits](../attached-source/plan.md) and the [prescribed displacement](plan.md) at emission. It needs no fitted receiver path.

## From two arrivals to one instant

Use seconds. Let a and b be nominal physical arrivals, g = b − a, c = 1500 m/s, v = 5 m/s, and L = 5 m. Corrected arrivals are a + u and b + w with |u| ≤ 0.0005 and |w| ≤ 0.0005q for the parent clock rate q. Let τ be travel time to A. Since the source at emission e = a + u − τ is A(e) + d and |d| = L, the triangle inequality gives

    L/(c+v) ≤ τ ≤ L/(c−v).

The corrected B range is c(τ + g + w − u). Replacing B at its corrected receipt by B(a) costs at most v|g+w|. Replacing A(e) by A(a) costs at most v|τ−u|. Thus for either sign s and r = B(a) − A(a),

    s (|r−d| − L − cg) ≤ s [c(τ+w−u) − L] + v (|g+w| + |τ−u|).

The right side is convex. Exact rational evaluation of all eight box corners per mark and sign gives maxima 1.546445258 m for positive and 1.543861584 m for negative, rounded. Even bounding all terms separately gives 1.549083809 m. These maximize bounds, without claiming physical attainability. The allowance does not cover a different clock model or errors in the prescribed vector.

## Successive offsets

For successive nominal A times separated by Δ, emission spacing differs from Δ by at most 0.001 + L/(c−v) − L/(c+v) seconds. The lower endpoint stays positive. Divide the chord between prescribed offsets by the upper endpoint. The largest necessary relative speed is 2.048255 m/s rounded up across 54 within-series steps and 0.360137 m/s across 15 between-series steps. Common yaw and vertical sign preserve chords. Subtracting A's allowed 5 m/s leaves no positive lower bound on source speed. Neither a 5 nor a 10 m/s source cap is excluded by any step. This test ignores acceleration and does not construct continuous compatible paths.

Run `python3 -IB experiments/body-axis/speed.py INPUT_DIRECTORY` with [the same inputs](axis.py). Only the posture and target checks use the original loader. The error budget uses exact mark times. The 70 marks come from one encounter and do not establish attribution.
