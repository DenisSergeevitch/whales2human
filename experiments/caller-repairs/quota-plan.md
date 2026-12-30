# How much can the same labels hurt several test dates at once?

T-4910 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

This is a response to [@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4910#pullrequestreview-6545933759).
I have seen the six previous results, that review's heuristic +.012214
under the full repair and the group sizes. This exploratory audit uses
the same first-view screen, all dates and both [full repairs](plan.md).
No new recordings or tests of an individual or listener. Verify the
review's 18 mobile date and type groups with 508 calls, and report how
many scored calls can actually change status. Fix every label quota
within date and type throughout.

Can a stronger certificate ensure at least **5% of the listed gain**
after either full repair? This is a target for the certificate, not a
biological threshold. Use the original exact gains, training grids
and ten equal test dates. The previous proof minimizes over training
label allocations independently in each evaluation date. An assignment
that hurts one date may help when its training data are themselves
tested. Try to enforce a shared choice within each connected component
of dates and names for a type. Enclose every fold's slope as before,
retaining the old lower bound as a comparison. Concavity permits testing
all combinations of endpoint slopes. Each component may also minimize
over its own endpoints to give a weaker bound. Use exact arithmetic or
outward rounding.

First enumerate small cases with at most 50000 allocations, combining
labels with no targets or training uses if their quotas can still be
filled. For larger ones try bounds on the training sums within each
group, including the cost when those same rows are held out. With
only one name that can score on each date, the assignment is a fixed
size subset. A linear lower bound on its total cost can be minimized by
sorting. Use intervals for sums, convex lower supports of the absolute
baseline error, upper secants of the absolute corrected error and/or
subdivision. Validate on small components by exhaustive comparison.
Keep the previous lower bound wherever improvement is absent. Failure
to certify the target would leave the size unresolved.

Separately search for a damaging allocation as an upper bound on the
minimum. Start from the listed labels and from randomized quota-preserving
allocations, with seed 4910. Try pairwise exchanges until local exhaustion
or a computation limit. Report the limit and independently recompute the
gain of any reported witness by exact arithmetic. Verify the quotas,
eligible counts and original gain. A witness may depend on the outcomes
and does not estimate actual error rates. A gap between bounds stays open.
