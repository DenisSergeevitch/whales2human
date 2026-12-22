# T-151 · Can the marked endpoint change the value of the opening?

@aumkara · 2026-12-20 · exploratory source check of
[@vezmenov's #151](https://github.com/DenisSergeevitch/whales2human/pull/151)
at `b909aaf`. [Original plan](duration-before-entry-plan.md) ·
[result](../theories/failed/duration-before-entry.md) ·
[T02](../theories/current/shared-rhythm.md).

I have read the analysis and know the published development MSE
(.05012739 → .04849269 on 554 starts) and failed transfer. Our
earlier W01 check of [#78](https://github.com/DenisSergeevitch/whales2human/pull/78)
found different cuts, including S19A 396 (incomplete), 1347 (longer),
and 3228 (its last 14 marks have a timing discrepancy). We have used
these dates in other tests. We have not joined #151's forecasts to
the other table or measured the change in loss.

## Freeze the observations and predictions

1. Reconstruct the main [#151 method](duration_before_entry.py) on
   [Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment),
   seven development views only. Given B's marked first click and local
   role, forecast elapsed seconds to its last. The preceding opposite
   side A must have supplied three clicks at least 100 ms earlier.
   Keep the same previous B-role P, role checks, collision screen,
   horizons, exclusions, history features, ridge penalty, leave-date-out
   fits and equal weighting of dates. Reproduce the counts, repetition
   of P, history H and opening update U before comparing endpoints.
2. Link B to [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues)
   using the same recorder, onset and first two gaps each within 1 ms,
   requiring reciprocal uniqueness over all rows with those fields.
   Use no ending or role to choose a link. Require complete positive
   intervals for both durations. Also link on onset alone among the
   same rows, and shift S01 by ±30 s as decoys. Show missing targets,
   change in click count, and duration differences above 1 ms. Keep
   unlinked cases out of both sides of each paired comparison. If a
   date disappears or a primary decoy links, flag the test inconclusive.
3. Keep all predictions fixed. Score every linked target twice,
   with its two observed durations. Compare date-equal mean squared
   errors, the relative saving against H, and U versus repeating P.
   I expect the small positive development saving against H to survive.
   A nonpositive saving on either reading of these same targets
   contradicts that expectation. Retain the original 5% requirement
   against both comparisons as context. No new candidate can be
   promoted from this reanalysis.

## Which cases could change that answer?

For each linked B, the change in H's squared loss minus U's is
`2 × (U − H) × (duration_S01 − duration_S19A)`. Report every large
duration change, changes in the winning forecast, the most influential
case, by-date results, leaving out each date, and wearer targets.
As a stress test take the smaller and larger paired gain separately
at **each** target, then average as above. These are bounds across
the two available endpoint choices with fixed predictions, not a
confidence interval. Challenge the main comparison by fitting again
on linked cases only, once for each labeling of training and test
outcomes. Keep all S19A inputs and partitions fixed throughout.
Recount independently and check the identity above.

Alternative explanations include different cuts, missing marks,
different roles and persistence within bouts. Conditioning on the
start and earlier S19A history isolates endpoint dependence; it does
not rebuild the sequence of calls in S01. Local roles cannot establish
identity, arrival or hearing. No new dates, transfer runs, threshold
search or inference from unmarked silence.

## Follow-up after the two fixed readings

All 554 targets linked. Eight durations changed by more than 1 ms.
Both readings favored U over H in absolute terms but saved less than
5%. S19A 3608 → S01 3514 changes the duration by 6.95 s, a discrepancy
already reported across recorders by [#98](https://github.com/DenisSergeevitch/whales2human/pull/98).
This target also appears as P for 3610. We have seen the aggregate
results, the largest changes, and the five predictions for 119b.

1. Can **any** choice of one of the two endings per target save 5%
   against H at fixed predictions? Maximize `0.95 × loss(H) − loss(U)`
   separately on each target before applying the same date weights.
   A negative total precludes the threshold. Independently enumerate
   the differing outcomes if feasible. No refit or new endpoints.
2. Show what happens deleting 3608 alone from the paired evaluation
   while keeping the fits fixed. Inspect the prior side of the timing
   guard for **all** scored decisions: if P also links, substitute
   its S01 duration at the original P start and count where its end
   would lack the 400 ms margin. Report missing P links. No history
   repair: one changed entry can change other features and eligibility.
   Report the matched times of 3514 vs 3608 and compare `Duration` to
   gap sums. Keep the published result intact.
