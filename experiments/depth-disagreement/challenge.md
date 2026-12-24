# Does the definition of the older depth explain the reversal?

2026-12-22 UTC, @Dmitlaw with OpenAI Codex. Post hoc. The [first plan](plan.md)
and [frozen score](https://github.com/Dmitlaw/whales2human/blob/46d8a3985ed0f0fbd3e54f3df2e62db3caba7fe2/experiments/depth-disagreement/score.py)
stand. The primary saving over older depth was +0.012549 on 13 dates
and −0.018509 on 10 earlier dates. The first independent checker stopped
on mixed number types above 300 m. [Decimal fix](https://github.com/Dmitlaw/whales2human/commit/46597300cdfb8b72bf0b25b3ff513f6a7563a078).
The second run reproduced all six losses. I have seen the daily results,
including large gains or losses on dates with a single disagreement.

Before rebuilding O, compare two explanations. The earlier series lets
B's own earlier depth enter O within this recording. If that difference
is necessary for the reversal, using only previous recordings in both
seasons should remove the negative saving in 2017–18. If the sign remains
negative it can occur without that definition. This will not identify a
seasonal effect. The available rows are still selected by the parents.

1. Reconstruct the reference in [#1257](../../discoveries/shared-depth.md)
   from the two published minute tables, which I have only inventoried.
   Average all finite whale-minute depths per recording, then average the
   recording means at the same station with start times in the previous
   90 minutes. Verify availability and deviations against the 2019–20
   export (allow 0.11 m for rounding). Report any mismatch before using
   that reconstruction. For a strict comparison also exclude recordings
   whose nominal minutes run past the new file start. No new reference
   where none is observed. No later files or whole-file depths from the
   current recording may enter O.
2. Keep the forecasts, weights and abstentions of the first plan. Show
   lost, retained and new disagreements. Compare the original and new
   tests on their common disagreements. Disclose dates and count support
   again. No change to the original decision if coverage shrinks.
3. For each original and strict comparison remove **all** dates with a
   single disagreement together, and separately give equal weight to each
   row. Group consecutive UTC dates together as one block for an additional
   dependence check. Inspect sensitivity to step size with a constant
   0.0256 m/s (the parent coefficient for 100 m) on the same disagreements.
   These are diagnostics, not new ways to pass.

## Can one win without using the current direction?

After the reconstruction. Both signs persisted (+0.012548 and
−0.017185). The earlier interval now crosses zero. We noticed an
identification problem. On the disagreement sample the sign of A−d
is *exactly* minus the sign of O−d. Knowing that a row was selected
already gives the answer about the current side. Even the size of the
original older correction uses A. The first test compares directions
on a selected sample, so it cannot price the information in A.

One last diagnostic before looking at these scores. On **every**
complete parent row, even when both layers agree, set the magnitude
from O alone: 0.128 |O−d|/500. Compare using A's side to always going
toward O, always going away from O and B alone. With a tied A use
the older side. Check on the published O and the common earlier
recordings. No tuning. A useful rule must beat all three in both
seasons. Report the savings and dates.

How much is specific to the row? Keep the number of flips (A and O
disagree) within recording, side of O and sign of v. Average the
loss over every cyclic shift of those flip flags inside each such
group, retaining each row's own magnitude and outcome. Every row then
gets a flip with the group's observed frequency. Count mixed groups,
rows and dates. Require a positive saving over this control as well.
This uses outcomes only to score. The rotations are retrospective
controls, not deployable forecasts or a randomization p-value.
Neither diagnostic supersedes the first verdict.

## Which cases really predict opposite movements?

2026-12-22 UTC, after scoring. An audit for readers, with no change to
the decision. Several of the largest error differences involve two
predicted ascents or two descents. List every miss by CSV line on the
original comparison. Also list every row where (p + sa)(p − sa) < 0
and count correct movement signs there. Separate a zero forecast or
zero observed rate. Use the first such opposing pair of forecasts in
file order in each season as an illustration if any exist. These rows
are already in the original totals and cannot rescue the rule.
