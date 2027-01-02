# Is an entire opposite run at an outer end necessary?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory proof attempt after the [edge tests](edges-plan.md).
In Ends we needed room for 14 starts at an outer edge at the full
budget of 195, or 20 starts at 115 after the largest date was omitted.
Those minima might reflect allocation of unobserved time inside long
gaps. Here is a stronger proposition to challenge before computing
its lower bound.

In the original omission-only problem of
[#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238),
allow arbitrary timing, no minimum duration and even entirely hidden
blocks. Keep all listed roles and times. Consider a corrected block
containing **all** listed starts of a permanent run in the
[first plan](plan.md), with only one role among those listed starts
and exactly one role change in the corrected block. The inserted
opposite role in this case must be a contiguous prefix or suffix
outside the listed span. The number of these opposite-role starts
is the quantity to limit. Impose no such limit anywhere else.

Hypothesis. Even when all other allocations have no capacity limit,
every nonpositive repair at or below 195 additions contains at least
one such prefix or suffix of at least 14 opposite starts. At or below
115 after removing the dominant date, it needs at least 20. A positive
lower bound when capping the indicated count at 13 or 19 respectively
would suffice. If the bound fails to be positive report the limit
actually proved. Check sharpness with the finite schedules at 14 and
20 by counting these prefixes or suffixes separately. Use only these
panels, budgets and samples.

Develop a second recurrence from the costs of compulsory bridges,
with no reuse of the finite capacity optimizer. Allow an arbitrary
number of unanchored additions to earn their best possible score
as in the [earlier derivation](https://github.com/DenisSergeevitch/whales2human/pull/4238).
Use rational or enclosing arithmetic and check the lower bound against
small enumerated schedules. This is a property of the corrections
allowed by the mathematical model. It would not establish real
missing runs.
