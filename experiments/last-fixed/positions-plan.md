# How much of the older-order score comes from position seven?

T-4279 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [first plan](plan.md) and
[control correction](control-note.md), after seeing the results.
The primary gains are +.002973 bits in S02 and +.006717 in S19A.
The joint prediction failed. With the latest band fixed, agreement
at position seven alone gains +.002707 and +.040707 respectively.
In S19A it could help because the same role returns after one other
call. The role assignment may itself be wrong.

Keep the primary matches, date weights, test windows and earlier
exclusions. Make the following **diagnostic** calculations with
no further decision or model selection.

1. For each of positions 1 through 7 in isolation, report gain
   against B, gain against its averaged shuffled forecast P, and
   the gap between the latter and gain against individual shuffles.
   Check the seven forecasts average to the main ordered forecast
   in probability space, separately for every observed query.
   Compare the average of their log gains with the main log gain.
2. On S19A only, split the position-seven gain by the local Whale
   labels at positions 7, 8 and 9. Use return (7=9 different from
   8), all same, last two same only, first two same only, all
   different and any blank separately. Also distinguish windows
   with overlap or touching among the last three by asking whether
   both adjacent gaps are strictly positive. Keep fitted scores
   fixed. For each group report numbers, dates, contribution to
   the date-weighted mean and the date mean among cases of that
   group. Give sign counts and the range omitting one test date
   for the measured position-seven gain. The role at position 9
   is an oracle used to describe errors after scoring. It may
   never enter a prediction.
3. In both sets fit a new comparison with bands 7 **and** 8 fixed
   in the key and a common histogram of 1 through 6. Require two
   matching training dates and at least two older-six orders.
   Use the original agreement rule on the six positions, compare
   with its blind forecast and enumerate all distinct shuffles as
   before. Report sample losses and both older-seven and older-six
   results on the common queries. This comparison changes the
   available matches as well as which positions move.

No role claim, biological interpretation or independent support
is established by these secondary checks.
