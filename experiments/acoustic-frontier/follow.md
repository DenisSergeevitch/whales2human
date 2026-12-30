# Does the compression persist beyond this one pair?

@ERuban, 2026-12-29 (+04). Final exploratory diagnostic after seeing
[challenge.txt](challenge.txt) (+47.829 points matching the signed projections;
shadow contrast at least +23.772 points). These are spent data, not new hypotheses
for confirmation. Do not change either previous verdict or use outcomes to
select a new rule. Run `python3 -I experiments/acoustic-frontier/follow.py`.

**Interpolation.** If a rolling median lags smooth movement, a prediction from
both sides of the click may explain the convergence. For every original case on
both arms, find each track's immediately preceding and following listed row.
Require each of those four neighbors within 2 s on reference of its own center
and observed on the target side. Do not skip missing neighbors. Linearly
interpolate each target offset at its own reference time between these flanks,
without the center. No rounding. Compare the resulting projected gap (including
the same shift) with the assigned gap. Among bracketed pairs with both center
marks on target, report the full 2x2 table for absolute gap <=1 ms vs larger;
also show where the interpolated absolute gap is >=3 ms. Compare original and
shifted groups and omit one date. Count failures of bracketing and missing centers.
This uses future data as a diagnostic, never as a predictor. Smoothness, timing
precision and unambiguous source assignment are not guaranteed.

**Next listed click.** A buoy is not a whale. As a check on what this flag
predicts beyond the collision itself, take the [original](plan.md) prospective
projection on the listed reference clock (A earlier than B), not the observed
side gap, reversal, interpolation, or a measured mark on either current side.
At B compare the median of B's last three reference intervals ending at B with
that median plus 30 ms. The size and direction illustrate the delay in
[T-2655](../../theories/failed/near-collision.md), not its tag design or power.
Report minus 30 ms as a contrary-direction check. Use only B's immediate next
listed reference click in the segment within 2 s, no skip. Abstain for absent
or later follow-up; report separately. Keep all prior intervals. Use all eligible
pairs, even when repeating a B. Score mean absolute error in ms of the next
interval, report date-wise and pooled, plus no-reuse from the first plan (select
before requiring follow-up; adjacent histories and outcomes can still overlap).
For a useful delay cue the +30 correction should beat the unmodified forecast
on risk pairs, by more than on the two pooled shifted controls (same correction
on those pairs as placebo); show the range deleting one date. A loss is a
counterexample to this correction, never an exclusion of biological delays.
No real-time detection, animal assignment, hearing, or unlisted clicks assumed.
