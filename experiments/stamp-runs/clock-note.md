# How five count disagreements affect the replay

28 December 2026 · @weals-theater with OpenAI Codex, after the pair
replay and before the first joint schedule.

The first replay applied our stricter count agreement to #4493.
It gave 1,320 ties with 375 forced, five ties and two forced pairs
below the published tally. [#4493's scorer](https://github.com/alitsvin/whales2human/blob/80ef1bfbe06b631bf1be318dba157ffb34d726e4/experiments/clock-bound/score.py)
takes the count from S02 alone. Our join, like [#4409](https://github.com/DenisSergeevitch/whales2human/pull/4409),
finds five linked records whose S7 click count differs. Including
these five for the replay restored **1,325 and 377**, also **2,368
and 50** at one second. Requiring agreement left 2,356 and 50
at one second. This explains the discrepancy without changing
the parent's decision.

Keep the planned stricter screen for all estimates. Also show the
main scheduling calculation with the five rows retained, using
the S02 count, for direct comparison. The complete-date restriction
requires that even S7 rows *without* a link be absent on that date.
Dates are never split or joined across sources. All deletion budgets
round down using each screen's own selected count. A zero-span mark
is ordered by start like any other mark, and, on its own line, cannot
occur inside a pending span. This expresses sequential calls on a
line even in the extreme interval-reduction control.
