# What if the two next starts may be far apart?

21 December 2026 · after the first scores. On S01 we saw a 15.74 ms span
gain, −4.35 ms pooled and −14.21 ms without reused rows. Adjusting the
duration forecast cost 15.77 ms. The second starts alone looked closer
in period by 168.79 ms and last-coda lengths by 39.20 ms, compared with
rotating B alone. Even the first gap looked closer. Period gain was
581.93 ms on sw103a. No new data. These motivate a selection check.
Preserve all initial scores, including the negative verdict.

## Remove the second pairing requirement

Same sources and quality screens. Each two consecutive onsets within
(0,2] seconds with exactly one role 1 serves as the anchor. Here A
starts first at the anchor. For each role take its first later same-role
start in REC, even with intervening other roles or a swap of order.
Do not require the two returns to be close or adjacent. No substitution.
Require four unique onset times with no ties in REC, no disputed credit,
both own periods ≤10 s and strictly after the corresponding own endpoint.
No extra 400 ms filter. Count missing returns separately. The target
is conditional on two annotated returns. No forecast at this earlier time.

Use the original within-REC ordered-role cyclic controls, grouping by
anchor roles and sorting by B1. Report observed and rotated gaps in
period, first interval and duration of the second codas rotating B
alone, then remaining span compensation on rotating both second
durations together, all dates equally weighted. For B earlier on
return keep the lag signed. Repeat on disjoint quartets in anchor
order, and with consecutive groups of 4 within each rotation block
(retain short tails of at least 2) to limit local tempo drift.
Repeat the period and duration comparisons on different final counts,
and among those with both final codas exactly five clicks. In the latter
compare also mean absolute distance across the three fractional interior
click positions as in #310, rotating B. This separates overall length
from normalized shape. Rebuild every block after restriction.

## A stricter rival for common pace

Require also a unique immediately preceding same-role start per anchor
role, within ten seconds of its own anchor, with no disputed credit or
same-role overlap. Compare how close A and B periods are on the next
cycle and how close their changes from the previous own period are.
Changes sharing the same anchor times can be coupled mechanically.
For a second comparison subtract half of each previous period and
half of that role's within-REC mean next period in the eligible block
from its next period. Rotate B's residual as a unit. This is a
retrospective comparison and the local mean includes the case itself.
Rebuild blocks. Report gains, by-date directions and leave-one-date
ranges on both panels where defined. No new acceptance threshold.

Lastly, restrict the original span control to quartets where every
rotation in the original block preserves final counts by role, by
splitting blocks on the two final counts. Report coverage, gain and
sensitivity to 29 April. Inspect the largest absolute-drift case
with unequal final counts and the most influential small date.
Do not turn any secondary pattern into a new listener claim.
