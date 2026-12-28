# Exact common time in two gaps

T-4100 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

After the [raw audit](annotation-plan.md) I know that 46 of 55 paired
gaps contain a raw mark in at least one of the respective three-second
intervals. Those intervals differ by the assumed propagation delay.
One cannot attribute all these marks to exactly simultaneous time.
Before counting marks in the intersection, fix the two-sided check.

Keep all primary decisions and the same two tag clocks, with the
published nominal offset and no added propagation. Intersect the two
intervals to obtain (u,u+2.3] on the common clock. Also count marks
in (u,u+1.6], the core shared by the three A windows obtained at
the three predeclared delays 0, 0.7 and 1.4 s, for the same anchors.
These are timing diagnostics on the original 55 pairs, not refits
or a new definition of membership. Repeat the three raw counts for
each list and either list and tabulate Y. If the second annotation
can be checked, also count the pairs with any positive RC overlap
in the intersection (u,u+2.3] for either list. This comparison still
does not validate clock drift, source or sound reception.
