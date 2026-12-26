# Is 6i acceptance stable to a missing reference date?

Local exploratory sensitivity by Codex for @alitsvin. [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
used one earlier day per candidate. Local calf-rejection (5902852bd)
omitted evaluation dates, calfquota compared ranks and calfrepeat
(b2a0a1919) revealed both false names on each 6i date. This changes
the history, keeping every query fixed. [#1275](caller-by-type/plan.md)
used two-day support on a different gallery. No new recordings,
caller validation, age, listener, action or causal claim.

Use corrected [#1950](caller-truth-screen.md) S24G links to S01
(date from Excel origin 1899-12-30, count, duration and ICI1–9 at
four decimals). Require all 160 distinct single matches for 6070/6068.
Keep all [#1201](id_verification.py) named S01 queries in 2007–10,
and report separately those matching the pooled date/unit/type/count
cells (113) and their 6i subset. Train on 2005–10 strictly earlier
dates only. Require four-digit nonzero IDs, single-letter unit,
nonempty non-noise S01 type, 3–10 clicks, positive gaps and duration,
no same-day exact gap-vector duplicates including unnamed copies.
Waive name only for pooled queries, retaining invalid rows as abstentions.
Do not train on pooled or zero-ID rows.

Same unit/type/count templates average gap shares within day then
across days per ID. At final click require two or more candidates and
a unique nearest template by Euclidean distance. Issue only if distance
is strictly below half that template's nearest-rival distance. Show
roster size, per-name call and date counts, distances, radii and
ratios. For each query remove each earlier contributing date in turn
for all names, rebuild every template and radius. Other dates cannot
change results. Separately require two distinct earlier dates per
retained ID with the same two-candidate minimum. Also jackknife that
rule. No replacement data or new cutoffs.

Summarize by panel and type, including wrong, correct, withheld,
loss of competition, new offers, switches and original offers retaining
the identical name through every single history omission. Require all
four pooled 6i suggestions to keep the same name through all omissions
and the two-date restriction to call their support stable. Compare
stability for named controls and all types without pooling distinct
queries as independent evidence. Identify any loss from insufficient
support separately from distance rejection. Run
../inputs/env/bin/python -IB experiments/id_calfgeometry.py ../inputs
