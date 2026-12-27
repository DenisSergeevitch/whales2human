# Does an arbitrary clock also produce eligible pairs?

The [separate rosters](id-landroster-plan.md) reuse #3139 observations
but ask a different question from continuity or the baseline estimates
in #3414 and #3426. If time labels arise from regular trains rather
than common arrivals, breaking alignment may still supply comparable
numbers of test queries. The earlier #3536 linked-table results are
known. We have not seen performance on these lists.

For every eligible minute before 5 November with one or more A
and two or more B groups, run the exact #3139 link search on the
original times and again after translating **all** B times by +10
or −10 seconds modulo 30 s, sorting each train. Also reverse all B
times at microsecond precision (29,999,999 minus the time). Keep
groups fixed. Rerun the full lag search and uniqueness filter,
including both sides, under each perturbation. Count recording
pairs with at least one mutually unique link per UTC day and overall,
one vote per pair. Require the original to exceed all three controls
pooled and after dropping each date. Otherwise flag weak timing
support. A shifted link can be real periodicity, not a false label
estimate. No result validates individual identity or propagation path.
