# Why is the isolated subset different? Post-score audit

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

The original two gates missed. In the sensitivity with no other
listed onset within one second either way F beats H by 8.434% and A
by 6.217%. G beats F by 4.229% but loses on one deletion. I have
seen the controls and scores. Before using a pitch oscillator as a
baseline it matters whether a study could know it was in that subset.

Use the main 1,789 opportunities and the original table of all starts
on each tag. For each case, drop other starts at the exact same time
from the definition of before and after, but record ties and refuse
isolation if any tie. Compare these masks in both training and test:

1. No other onset in [t−1,t] (prior).
2. No other onset in [t,t+1] (future).
3. No other onset in [t−1,t+min(1,d)] (information through click three).
4. No other onset in [t−1,t+1] (the two-sided sensitivity).
5. The complement of (4).
6. Subset (4) with d < 1, separately from d ≥ 1.

Intervals closed, current row itself always ignored. Count how many
cases change from (3) to (4) by date, how many in (4) depend on
post-decision screening, and which cases (3) drops versus (1).
Underlying detection and role recognition delays still not known.
Recompute H,A,F,G on each mask. Compare also training on **all**
opportunities and evaluating on each mask, no change of training
weights even when the held-out group loses cases. In each setting
report group support, MSEs, primary and G savings. Omit one group and
refit for (3) and (4). In any subset aggregate on represented dates
and groups only, abstain with less than two represented groups.

A large positive effect on a narrow subset may reflect an overfit
of one group, the single 20-case group 106 in particular. For
the main, (3) and (4) report absolute-error savings too. Tabulate
the change in the total difference of MSE F−H when each held-out
case is removed without refitting (renormalize that date and group).
This is a leverage diagnostic, not a new threshold or a search for
significance. Repeat (3) and (4) with both planned movement shifts
using their own available masks. Keep failed steps visible.

Coverage pilot initially lost one main opportunity when binary
floating-point ceiling moved 180521.00000000003 to 180522 at source
line 1165. A separate source reader using decimal arithmetic located
it. Use Decimal for that gate and round interpolation indices to nine
decimal places before bracketing. The other agent's first main scores
were known at the point of this repair. No threshold change.
