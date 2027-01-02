# Which calls need the repeatable law?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up **after** the first controls in the [original plan](plan.md).
Letting all class 2 calls vary freely gave a numerical upper bound
below 3 × 10⁻¹⁵ with exact repeatability in classes 0 and 1 and zero
measurement error. Those two classes include unscored neighbours.
Is extrapolating their response law outside the 118 anchors necessary?

Keep the six schedules, weights, 50 lags, cap and exclusions unchanged.
Use two assignments to the three classes.

1. As planned, classify all marks by label and count.
2. Keep classes 0 and 1 only for the 84 weighted targets and 34
   weighted controls respectively. Move every zero-weight mark into
   class 2. This weakens the shared law, including for other marks
   of the same type.

First use zero noise and variation radii (0,0,B). On each date discard
every time touching even one class 2 contribution. Count the remaining
times with active contributions. Compute the rank of their integer
design over the 100 shared levels in classes 0 and 1, and again with
the target-minus-control sum row appended. Its first 50 entries are
+1, the rest −1, since the arm weights sum to ±1. Use exact rational
elimination. Expect equal ranks in the first assignment. An increase
under the second would show an ambiguity. Any null vector can be
scaled small enough to cancel its sums on discarded times using
one free class 2 contribution at each. If the ranks differ, compute
the actual sharp error by the original optimization with all times.

Then keep class 2 fully free and require exact repeatability in the
first two classes. Give every time a .0024 error allowance. Compare
the sharp bounds under both assignments with .012 on equal dates and
after each deletion from the plan. Report all values, including
failures of the expected rank. Require the same numerical precision
as for the original fixed scenarios. No new observations.
Run the same `score.py` command.
