# What if a single row is wrong?

27 December 2026 · Post hoc diagnostic after the [first plan](plan.md).
The main Dominica minima were 52 returns with K lines and 21 with
K+1. After screening the minima were 26 and 6. The six with a spare
line came from just four blocks, starting at CSV rows 326, 959, 1260
and 3120 with header 1. I know their lengths (55, 32, 12, 13) and
the other panels' totals. No count repairs tested yet.

For each of the four screened blocks freeze k = K+1 from the screened
block. Recompute the feasibility of **zero** returns after, separately,

1. changing one count by +1, at any position, with first and last
   times unchanged. This models one missed internal click in the count
   only. Do not invent a precise time or repeat the shared-mark screen.
2. deleting one whole row at any position, joining its neighbours.
   Do not resplit or lower the budget. This models an extra annotation.

Report number of edits allowing zero returns in each case and at each
block, without treating possible edits as equally likely. Check all
with an independent solver. Report how many of the four blocks retain
a positive minimum under **every** such single change. A positive
number cannot certify the original measurement or rule out multiple
errors.

Separately remove both records of each likely echo pair in
[#2524](../../theories/current/second-voice.md), splitting at removals,
then recompute the original and shared-mark analyses from the original
input. Its row pairs are zero-based data indices 899/900, 901/902,
3783/3784, 3785/3786 and 3798/3799 (add two for CSV lines). Report the
effect even if these rows fall outside the present panel. No change
to the original decision.
