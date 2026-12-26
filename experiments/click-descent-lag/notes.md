# Decisions · 24 December

[Plan](plan.md) d8bcab145 preceded the pressure matches. The old
calculation recovered nine links. Eight had pressure, seven remained.
For c3 and b4 on 2 March 2015 the lag fell from 252.35 to −3.34 s.
All eight 30 m lags were shorter. Conditioning on click lag can select
that difference. No change to the original test.

Post hoc before the second calculation, compare the count with shorter
30 m lag among click lags in [0,180) and among the **pressure** lags in
[180,900). For the discordant pair show first listed usual mark minus
crossing on each tag, pressure at that mark (floor tick), supplied z
and difference of delays. A fixed inter-tag offset cancels in the
difference. For c3 → b4, shift both timestamps on B alone (clicks and pressure)
by ±30 seconds relative to A. This is a stress test, not a drift bound.
Rebuild run filtering by loops, pressure by forward scan, independently
recount both endpoints and membership. Share input verification, native
time limits, tag offsets and parsed arrays.


## Review clarifications · 25 December 2026

The original plan is unchanged. Dates use Moscow time. The plan commit
was at 00:27:42 on 24 December (+03), 21:27:42 on 23 December UTC.
The four files moved from the path now used on main by T-2023.

The [parent screen](../companion-stop/companion_stop.py) marks only
the screened tag's own five clicks in each direction and pools those
flags over its groups. This checks 078c against a and b in one group
and against d in the other. The 60 s tests use absolute time differences.
The 078c span requires start ≥ low and end ≤ high, with [0,16316] in
abc and [16376,∞) in cd. No cross-group comparison for 061a was added.
After review we counted all rows between the cited marks and checked
the unpaired third tag. These diagnostics do not change selection.
