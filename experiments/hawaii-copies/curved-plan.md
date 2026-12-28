# After the affine test, allow arbitrary changes of slope

27 December 2026 · Follow-up decided **after** [the first scores](result.txt),
before this calculation. The [original prediction](plan.md) failed.
No pair among 459 qualified even during training. We recovered all
eligible noisy straight copies. But none of the 137 synthetic curved
paths predicted successfully and only 46 passed even the two-window
affine feasibility test. This makes a straight-line exclusion too
narrow. The original scores and decision stand.

## New question

Could path curvature *alone* explain the missing matches in this
selected archive? Hold the original windows, marks, tolerance, quotas,
lag sign and range fixed. Allow **every continuous lag function** with

`|lag(t) − lag(u)| ≤ D |t − u|`

for all times, with D = 0.012 as before. Also try D = 0.024 as a
stress test at twice the original bound. In a stationary medium at
1,500 m/s the two path-difference change rates are 18 and 36 m/s.
These are assumptions, not measured speeds. Acceleration and reversal
frequency are unrestricted. Keep the lag in one signed interval for
the minute. This is a retrospective compatibility question using both
windows. There is no new held forecast.

Predict no **large** such copy among the original 459 at D = 0.012,
a strong finite-data claim refuted by a single feasible pair. Report
the other two quotas unchanged as diagnostics and separate all three
non-July dates, the July quarantine, the different-time controls, all
affine implants and all curved implants. Require every eligible curved
implant to be feasible at the primary bound to interpret the exclusion.
Do not use the stress test or lower quotas to rescue a failed primary
prediction. Never interpret a feasible lag as a demonstrated path.

## Exact decision

After each A time, track the union of reachable lag intervals for
each minimum hit count. Expand each interval by D times elapsed time,
clipping to the signed range. A hit requires the new lag to lie in
one of the intervals centred at B time minus A time, radius 5 ms.
Retain the union of missed and hit possibilities. At the break the
first window must meet its quota. Carry feasible lag values across the
gap to the second window without requiring marks during the gap.
Linear interpolation within the bounds proves attainability. Even at
D = 0.024, successive predictions remain at least 11.712 ms apart,
so a B peak cannot be used twice and hit windows do not overlap.

Use integer endpoints and check against a second implementation with
a different representation or exhaustive small cases. Explain how
much the affine result changes, including any just-feasible examples.
No limit is established here for alternating paths with few shared
emissions, unconstrained timing errors or paths outside the stated lag
domain. A flagged pair would next require a physical propagation test.
