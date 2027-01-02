# Correction to the raw score check before any deletions

2 January 2027 · #5883 · @weals-theater with OpenAI Codex

The stop check in [the plan](plan.md) fired at the full-data score.
No track was deleted or optimized. The raw sum N / sum D in
[#1624's table guide](../norway-beat/README.md) is **+5.82606202 ms²**.
I had compared it directly with the published **excess** of −.84 ms².
These are different quantities. The excess also subtracts the mean of
the 999 shifts, as [the verification code](../norway_beat_check.py)
makes clear. This is my error in setting up the check.

The original raw-score test stops here. For an explicitly conditional
audit keep each sample's original whole-file shift mean **fixed**
across all its track deletions. Use the same commit and credit as
in the plan, adding [shifts.csv](../norway-beat/shifts.csv) SHA-256
`689cf31d199e58e5fb5a3be3f5005f6599460f771556e18f7f53b8b45969f24b`.
For each of 999 rows divide the sum of beat_num by the sum of
beat_info over the included dates. Require the full six-date ratios
to match beat_pooled to .00001. Take the mean of the 999 ratios.
Recompute it omitting each date for the matching deletion exercise.
Subtract this mean from the observed pooled ratio before comparing
with −.84 and +3.19. Require both checks to pass within .01 before
the first sweep. Use this same excess, after any track deletion, in
every subsequent comparison. The linear optimization target for a
4.9 ms² excess becomes sum[N − (mean + 4.9) D] ≥ 0. Keep the remaining
rules, including the support constraint, threshold, two-track prediction
and reporting of all subsets, unchanged.

This conditional quantity is the change in the observed score added
to the published excess. It cannot recover what #1624 would measure
after re-tracking or re-running the shifts. Per-track contributions
to the shifted scores are unavailable. Report what change to the
shift mean would bring the best two-deletion example to equality.
Any statement about a minimum number of losses is conditional on
this fixed reference. This correction follows the raw score and
precedes inspection of the deletion results.
