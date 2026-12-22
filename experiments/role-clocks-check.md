# Representation check after the main scores

The [original plan](role-clocks-plan.md) stays fixed. Its V to V+I gain
was +.0024617 on 521 starts. The actual second clock failed against its
rotation. This additional check is **post hoc**, on the same recordings.
It tests the estimator, with no new biological prediction or threshold.

The parent uses ridge on individually standardized columns. Write S=1
for B,C sharing a label and g for each gap term. The model already
contains S and g. Using (1-S)g instead of Sg leaves exactly the same
linear functions available since (1-S)g = g - Sg. Ridge need not assign
the same penalty to the same fitted function. Test both codings at the
unchanged .05. As a control, add a second copy of S alone. This adds
zero observations and zero information, but allows the coefficient to
be split across two columns, halving its effective penalty. Neither
check is eligible to replace the frozen result.

Show both comparisons on the 970 parent starts (A baseline) and the
521 two-clock starts (V baseline). Use the same date and loss rules.
If the conclusion changes under recoding, report that dependency. If
duplicating S works as well as the interaction, the score alone need
not imply different slopes. Check the original two-clock computation
by independently extracting the cohorts and fitting a raw-scale ridge
system with an unpenalized intercept.

## Descriptive breakdown after seeing the pooled counts

The pooled switch counts are 64/246 for B=C and 201/275 for B≠C.
Segments dominated by one label can make these percentages far apart.
As a descriptive sensitivity only, hold both the clean segment and C's
local role fixed. Keep cells with both histories. Compute the difference
in switch fractions (mixed minus same) in each cell, then average cells
equally within a date and dates equally. Show the retained support and
date directions. This contrast conditions on available histories across a
whole segment and is not a forecast. It cannot change the primary verdict.

## Past-only control after seeing the rotation and #1262

Our original rotation wraps the last value to the first in 112 groups.
That control can use later data. This post hoc diagnostic keeps only the
second and later eligible starts in each segment and B=C stratum. On
identical rows, refit U, V, V+I and a version of V with v from the most
recent **earlier** eligible start in that group. Do not wrap. Keep the
original model, scaling, date and consistency rules. Compare real V to
the lagged version and to U. Report V to V+I separately on those same
rows. This tests the second pause, not the repeat-label rotation in
[#1262](https://github.com/DenisSergeevitch/whales2human/pull/1262).
Changing the sample can also change the result. No new confirmation or
replacement for the primary test.
