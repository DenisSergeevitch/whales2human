# Can the missing targets account for the loss?

29 December 2026 UTC, after the negative forecast. Reuse [the
same six files, source checks and grouping](plan.md) as a diagnostic
of selection in #1624. A row requires next pace on its target but
also records the other side's next step or a blank. Reversing all
arrows lets the latter side fail. The forced survivor may induce
a dependence, and an edge with two losses cannot be recovered.

Before evaluating, group by original (date, t, track_a) as new B.
Require agreeing a_pace, da_prev and da_next including blanks and
unique other tracks. Confirm every numeric da_next has the reverse
edge and agrees with db_next, and blanks have no reverse. Account
for original B targets with no surviving A. Never impute a blank.
Use original b_pace and db_prev as neighbours, same features,
clipping and refits as in the first plan. Evaluate three outcomes.

1. Primary: failure of a stable measurable continuation. A blank
   or an absolute next change >= .10 is 1. A smaller step is 0.
2. Missing step alone including possible >.3 changes. Neither a
   known stop nor proof of silence.
3. Observed absolute change >= .10 among nonblanks only. Compare
   with the original model scored on that intersection, once
   with original features and once with the surviving neighbours.

Keep the original support, 1%, positive-slope, date and 999 rotation
rules on the primary. Omit the lag gate because a missing next step
cannot be followed on the released table. For the two diagnostics
report full and omission scores without a new claim. Quantify how
many single and double survivors there are per unordered pair of
tracks and bin. No claim about an effect outside this conditional
table. Run python3 -I experiments/pace-break-risk/reverse.py.
