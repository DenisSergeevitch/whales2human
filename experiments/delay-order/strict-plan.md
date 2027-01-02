# Follow-up on exact ties

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

After seeing the fixed-block answers allowing ties, we will test
how much of each result depends on counting a tie in whichever
order lowers the score. The four first failures with ties in the
[initial plan](plan.md) are 0.5580, 2.9126, 7.5610 and 10.0904 s
for A, P, M and C respectively. With A at 0.2 s, 63 label errors
can erase the excess. This check is exploratory and separate from
the original decision. The scores with ties stay visible.

On the same original full and reduced panels require all corrected
times within each block to be **strictly** increasing. Keep the four
delay models. For each model test the original failure allowance
for that panel, then any sufficiently small positive increase.
Find the infimum of failing allowances and report whether it is
attained. Also check 0.2 s for all four models and the joint label
error threshold under A at that allowance. No reblocking for this
check. Exact weak and strict order constraints will be compared
without rounding the measured TsTo values. Prove any discretization
at both open and closed endpoints and test constructed examples
independently.
