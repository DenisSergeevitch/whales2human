# Are different speakers or different collapse rules responsible?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc.** From the [first plan](plan.md), S03 has 57 returns against
51.681 at fixed directed counts (p = .0610). The two S19A comparisons
reported as +.081 under local shuffles in T-1852 gave different results
here. Wearer only, repeat removal, 81 against 80.586. Pooled, strict
removal, 233 against 193.607. They differ in their collapse rule, dates
and voices. I know these scores, the results for the other whole-date
and chain panels, and which days are long enough. No scores yet with
role-conditioned edges, a common date mask or reversed parsing.

**Same inputs, rows, tags and length screens as the first plan** with
sw078a included in the candidate dates. For each of the two collapse
rules (drop only repeats or also differences of one), use the dates
which meet the first plan's 20 valid rows and eight kept symbols in
both pooled and wearer-only series. Also restrict both rules to the
intersection of these two date sets. Compute K, number of triples and
exact expected K as in the plan. Report excess per triple. Include
the original 11-day strict pooled comparison as a reference.

**Role control.** On each of the above pooled views, attach the
retained row's Focal indicator (1 = wearer, 0 = other) to its count.
Keep the same count-based collapse. Keep the initial pair (count, role)
and the directed transitions between these pairs fixed instead of
only the count transitions. The outcome is still equality of outer
**counts**, regardless of roles. Collapse every possible x → y → z
return to a marked x → z edge to count its contribution across all
paths. Report observed minus expected changes. This holds adjacent
speaker-role patterns in aggregate, not a whole speaking schedule.
Others can be many individuals. No attempt to track their identity.
If the excess remains, adjacent role-specific counts alone need not
capture it. No additional test, significance cutoff or decision.

**Which end is read first?** The [D1 check in T-1852](../../theories/current/coda-order-reversibility.md)
showed that greedy absorption of neighbours can break time symmetry.
On the same initial forward masks reverse the raw valid orders before
collapse, then reverse the collapsed orders back for comparison. Do not
reapply length filters. Include even zero-triple sequences, if any.
Also do this for primary S03. Report how many count strings and how
many (count, role) strings change, and the same counts and expectations
as above. A role can change even if the count sequence does not.
An apparent difference is sensitivity to the parser, not a direction
test. Use whole days as before. No cross-panel pooling.
