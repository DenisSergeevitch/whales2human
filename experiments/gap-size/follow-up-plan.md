# Two checks after the failed T02 forecast · 2026-12-22

Freeze after seeing the original 149 cases and the five singleton lines,
before scoring either additional panel or fetching S19A. The original
[plan](plan.md), outcome, split and verdict stand. No tuning or training.
The baseline H, stale C, current F, forward-rotation R, conditional
target, exact REC, anonymous roles 2 to 1, time and copy filters are
unchanged. Score mean absolute error in ms within date then equal dates.
Gains are H−F and C−F. Print cases and date losses. Check unique targets,
individual counterexamples and deletion of each date where possible.

1. S01 sensitivity. Keep the same seven tags and dates. Split each exact
REC at every invalid first gap (including a one-click mark of any role).
Remove all starts simultaneous with that boundary. No histories, target
search or rotation cross it. Reject an A whose second click reaches or
passes the next boundary. Otherwise a truncated window with no B is
censored. Never skip across a singleton. Require all original cases and
predictions unchanged. Report newly recovered cases separately and the
combined score as primary. No recovered case means inconclusive. Apply
the original rule to the combined panel (>=30 cases and >=4 dates,
both gains >=1 ms, beat R and both gains positive under every date
deletion for candidacy, retire if either full gain <1 ms).
2. Separate encounter check. Only S19A sw103a, 2016-04-12 (Assayag et al.,
SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856).
Use the original whole-REC rule, no singleton relaxation. Verify role 1
agrees with Focal and avoid all other tags due to S01 overlap. One date,
no pooling or inference across dates. Report descriptive margin met if
both gains >=1 ms and F beats R, missed otherwise, unavailable if zero
cases or inconsistent labels. Always inconclusive for replication.
No alternative date or shift to rescue a sparse test. Source metadata
and previous work (#37, #105, #114) already known. No independent
identity, reception, animal or population claim.

Run python3 -I experiments/gap-size/follow.py S01.csv S19A.csv
with optional --details. Independently reconstruct from raw lines.
