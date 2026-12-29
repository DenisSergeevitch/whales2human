# Follow-up on the choice of forecast moments

28 December 2026 · T-4397 · Performed by: @weals-theater with OpenAI Codex

The forward-minus-reflected gain was +0.000762 at equal weight,
with a date interval crossing zero. I have already seen the four
component mean errors for each orientation. Their arithmetic implies
a positive forward advantage restricted to selected calls and a
negative one on controls. Changing which moments matter for evaluation
can reverse the sign. This is post hoc, with no change to the original
prediction. All [original rules](plan.md), data and splits stand.

1. For the original frozen fits let p be the fraction of total
   evaluation weight given to selected calls within each encounter.
   Report the affine difference (forward gain minus reflected gain)
   at p = 0, 1/5, 1/2, 1 and its zero, if unique and interior.
   One fifth gives equal weight per moment. For each of these
   **fixed** p report paired 95% date intervals as in the main test,
   same seed. No simultaneous coverage. Give the range of crossings
   after deletion of any one deployment. If a crossing is lost,
   say so and count it.
2. Repeat this table after fitting both models with equal weight
   per moment in both orientations instead of half on the anchor.
   Recompute all training standardizations under those weights.
   This distinguishes evaluation mix from changing the learned rule.
3. Challenge the role of common offsets. In each encounter and
   orientation pair the selected call with each of the four controls.
   Predict the difference of the outcomes by subtracting the two
   fitted predictions. Score that difference by squared error, average
   the four losses, then average encounters within dates and dates
   equally. Report both gains and the paired date interval for their
   difference using both pairs of fits. This is a retrospective
   contrast, with no claim of timing specificity or a new pass rule.

Use independent calculations to verify the two orientation fits
and signs. These controls describe the existing outcomes. They do
not search for a weight at which to declare success.
