# Can an incorrect name recur on a second day?

Local exploratory audit for @alitsvin by Codex. [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
measured single issues. Local calf-rejection (5902852bd) already exposed
82 pooled shape offers, five after gating, four on 6i. Calfquota
(f68a98fe3) compared ranking at equal counts. Here ask whether wrong
names coincide within and across dates, conditioning on roster mix.
No fresh encounters, behavioral target, listener, age or caller claim.

Keep 160 S24G calls pooled as 6070/6068 on 2008 May 5, 2009 Feb 11,
2010 Feb 12, Mar 3 and 4. Use corrected [#1950](caller-truth-screen.md)
unique S01 keys from Excel date (epoch 1899-12-30), click count,
duration and ICI1–9 at four decimals. Keep [#1201](id_verification.py)
2005–10 screen: one-letter unit, nonempty non-noise S01 type, 3–10
clicks, positive duration and gaps, no same-date gap-vector copies.
Train only on four-digit nonzero named rows on strictly earlier dates.
Both possible IDs are absent. Named controls are every screened named
query on pooled date/unit/type/count cells (113). No same-day order.

At final click, require at least two earlier IDs in the same unit,
type and click count. Average gap shares within day then across days
per ID. Compare unique nearest Euclidean (primary), #2333 gate
(distance strictly below half that template's nearest-rival distance),
and the most frequent ID by prior coda count, abstaining on ties.
No linkage or training from pooled queries. Retain all abstentions.

Group wrong suggestions by true label (one pooled set or individual
control), unit F, type, click count and date. Count all unordered
pairs of errors and those sharing a predicted ID. The primary score
equally averages the same-ID fraction over groups with at least two
errors. Also pool pairs and show individual groups. Given error
counts, compare to independent draws among eligible wrong names
proportional to earlier coda counts, and uniformly by template.
Exclude true control ID only in this conditional error null. Expected
same-ID fraction is sum of squared probabilities. Require excess over
both expectations through each omission of one day or type (history
fixed), else no robust excess. The null ignores template geometry,
shared calls and dependence. No independent-trial test.

Cross two distinct dates only within the same group excluding date.
Count all error pairs, same false names and distinct false names per
date pair, with expected pair counts from the dot product of the
two historical distributions. Count unique type/name keys with two
or more dates, once per true label, and report how many type groups
offer multiple days. For named controls also count true names issued
correctly on multiple dates. Pooled overlaps are upper bounds on
potential same-caller confirmations. No assumption of identity across
queries or ordering within a day. Run ../inputs/env/bin/python -IB
experiments/id_calfrepeat.py ../inputs
