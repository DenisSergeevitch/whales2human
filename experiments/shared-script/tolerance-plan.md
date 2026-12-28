# How much agreement between click gaps does the three-date result need?

T-4299 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc sensitivity.** The [first plan](plan.md) and its decision
on all eligible registered links stand. The [local test](local-plan.md)
also remains unchanged. An independent audit has already reproduced
the global and local results. Among the 333 links found by the usual
rule, it also tried 0.5, 0.75, 0.9, 1, 1.1, 1.25, 1.5, 1.75 and
2 ms as limits on the largest corresponding inter-click gap difference.
At 1 ms, 319 links still satisfy the support requirement but renaming
has a positive cost on only two dates. A direct scan of conflicting
pairs places the first possible conflict on the first date at 1.325 ms.

Now check **every** distinct point at which the included links
can change, including the limits 0 and 2 ms. Start with the same
333 usual-rule links. Require equal declared click counts and all
corresponding positive gaps. Using exact decimals, keep a link
when the maximum absolute difference between corresponding gaps
is at most the current tolerance. This only filters existing links.
Do not look for different partners. Use the same blocks, marked
interval order, local labels and support test as before. Keep
the original chronological date ranks even when a date has no links.

Record all intervals of support, and all intervals with at least
three dates on which D₁ exceeds D₀. Check also whether the minimum
number X of one-sided changes over common orders is positive on
three dates, and whether that property is lost on adding links.
The latter need not be monotone because a newly included event can
break an adjacency. As a sensitivity to one uncertain match, count
how many dates would still have positive release cost after any
one eligible link on that date could be removed. Give compact
counts at 1 and 2 ms and the first supported three-date crossing.
Report a failed comparison if the support rule is met and the
original three-date condition is missed. These checks do not
establish which tolerance is physically justified or whether a
particular link is incorrect. Export only aggregate results.
