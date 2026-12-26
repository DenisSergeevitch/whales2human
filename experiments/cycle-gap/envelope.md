# Can any constant delay rescue the score?

26 December 2026, after the primary scores, per-row errors, flags and
joint selection audit. This is an in-sample upper bound on this
specific family of rules. No new prediction or validation.

Keep the 19 and 26 March FORK primary three-slot opportunities and
the capped absolute-error target exactly as in [the plan](plan.md).
The gain at +0.5 s is −0.0177875 s. We already saw all the residuals.
For every common d >= 0 replace the forecast p by min(4,p+d).
Average the gain equally across dates as before. Can even the best
hindsight choice reach the original +0.100 s threshold? Report the
maximum and maximizing breakpoints, and repeat allowing separate d
per date. Check supported decisions and unflagged S19A and S01 first
selections. Repeat at lower endpoints of censored Y. Since gain at
fixed d is nondecreasing in Y, the published catalogue score is the
most favorable completion for the retained rows.

For every row the only possible bends are 0, max(0,Y−p) and 4−p,
and beyond d=4 nothing changes. Evaluate the union of these points
plus 4. Verify by a different implementation on integer ticks, and
on the midpoints between consecutive bends.

Finally relax the first-X constraint and allow hindsight to choose
one eligible X per preceding B, preserving both arms on each day.
Use all eligible X in the two FORK days. For each d and date,
enumerate possible three-slot contributions within a B interval,
including zero count for a two-slot choice. Keep the largest sum
for each count, then maximize the mean among positive counts below
the number of intervals. Average the two daily maxima at the same
d, then maximize over d. The maximum over selections of functions
linear between consecutive bends is convex on each such segment,
so its peak is also attained at an endpoint. Report this bound
separately. It cannot be interpreted as an achievable prospective
forecast. Do not refit the reference clock, move an onset, infer
silence or promote a post hoc rule.
