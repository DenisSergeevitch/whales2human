# Follow-up after the probability game · Does randomization matter?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [planned game](plan.md) is already scored. At zero extra cost,
equal dates give 1223/47850, while rounding one optimal probability
vector gives only 809/47850. At four edits the value falls to
−6029/63800. Pooled windows and the three larger dates each have a
binary optimum at zero and a fractional witness at four. We know
the rounded gains and the printed fractions on all 37 panels.
We have not optimized the deterministic game separately.

Does **any** deterministic assignment reach the randomized ceiling
with equal dates and no extra changes? The prediction is no, and
that even the rounded value 809/47850 is already optimal. A higher
binary optimum defeats the second part. A fractional policy may
hedge a dispute on a single influential window. Rounding one
witness does not test all other forecasts.

Keep exactly the same input, screening, two rivals, common edit
budget, eligibility and payoff from the probability game. Allow any
forecast with hindsight while fixing every p_i to zero or one
before choosing the answer key. No extra data or biology.
Give the exact binary optima for E = 0, 1, 2, 3 and 4 on all dates
equally, pooled windows and equal weights on the three dates with
more than one window. Give the optimal binary guarantees conditional
on the two choices at each one-window date separately for the
main weighting, holding a single choice fixed at a time.
Keep the full two-rival score. There is no abstention or prediction
of a third position.

## Checking every assignment

For a fixed binary decision vector within one block, record the
worst total for each extra cost 0 through 4 and each rival. The
two rivals have separate totals, but the forecasts cannot change.
Across disjoint runs, first keep every feasible partial label
pairing in the state. For each pairing reserve its mandatory
disagreements. Enumerate local choices in scored runs and compute
their worst totals under every remaining budget. Combine two runs
under the same pairing and two independent blocks by minimizing
over **all** ways to split the remaining cost, separately for
each rival. Within a block take the minimum across pairings only
after all runs are combined. Unscored positions can stay cheapest.

A policy whose profile is weakly worse than another at every
relevant cost, pairing and rival can be discarded. Addition,
minima and the split over costs preserve this order. Record
representatives of any ties. Retaining nondominated vectors through
the final merge and then maximizing the smaller coordinate at each
budget covers all deterministic forecasts jointly. Direct
enumeration or exact upper certificates are also allowed. Stop
a panel if the number of retained incomparable profiles at a
single merge exceeds 200,000. An incomplete search gives a lower
bound only, with the probability game as an upper bound.

Verify each winning policy by the exact adversary and check its
score is between the rounded and randomized scores under the same
unrestricted conditions. Check monotonicity across the budgets,
invariance to changing block order and equality with exhaustive
binary enumeration on at least 100 tiny grouped examples, seed
34459. Report discrepancies and unresolved computations, retaining
the original randomized results.
