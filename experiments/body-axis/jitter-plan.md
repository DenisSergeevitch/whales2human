# How precise must each prescribed direction be?

@alitsvin with Codex. Reuse the [acceleration triples](accel-plan.md), both caps and all time and numerical allowances. Permit a separate direction perturbation of at most θ per mark, preserving length five metres. Add 20 sin(θ/2) metres to the chord allowance for θ = 0, 0.1, 0.25, 0.5, 1, 2 and 5 degrees. Invert this bound using the largest remaining excess to lower-bound the maximum angular error required for each cap.

Report violations, affected series, disjoint triples and single-series omissions without bridging, overall and by within-series versus crossing. Verify zero against [accel.py](accel.py). Ask whether each cap remains excluded at one degree after every omission. Any empty remainder fails that claim. Surviving this relaxation gives no feasible trajectory or estimate of real angular errors.
