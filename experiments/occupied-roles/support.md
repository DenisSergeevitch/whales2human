# Could empty rate bins account for the discrepancy?

26 December 2026 · @weals-theater with OpenAI Codex · after the first analysis

The [main plan](plan.md) gave a joint discrepancy of 15.7501 at
quarter seconds with common activity after a join and 4.3730 with
time-varying common activity. Nineteen of 262 observed slots have
a fitted zero W rate, as do 80 of 544 otherwise. C has no zeros.
The three impossible occupancies arose in the pooled comparison.
One join date, sw085, has a fairly large individual discrepancy
despite just two empty W bins. We have seen all primary summaries
but have not counted W presences on unsupported cases, recomputed
the result without them, or changed the rate tables.

Keep every input, rate rule, edge allowance and roster from the
[conditional comparison](plan.md). At the primary .25 s resolution
in both panels, try these post hoc explanations.

1. Report how many observed presences get an exactly zero rate,
   then drop every slot in which either integrated rate is zero,
   regardless of who was present. Compare both shared laws on
   that support. Do not transfer this selection to the main test.
2. Smooth each training curve across its own 120 age bins within
   voice class and pace. Mix rate in bin i with the mean of its
   two adjacent bins, repeating the endpoint at either end, with
   mixing weight .25, .5 or 1. No changes to the newcomer rate
   or age cutoffs. Separately add a common constant .001, .01, .1
   or 1 per second to each aggregate side during the observed
   interval. This deliberately weakens the fitted relative rates.
   Report raw and edge-adjusted gaps for both activity models.
3. Let an exceptional case ignore both fitted rates and attain
   any pair p,q in [0,1] with p+q≥1. Keep the main supporting
   contrast and compute how many such cases are necessary for
   compatibility, even allowing an adversarial choice of cases.
   Sort by the decrease in support. This gives a lower bound.
   Relax those cases one at a time in that order until the
   polygon reaches the observation box. This gives an upper bound
   with no claim of optimality if it differs. Keep the full 262
   or 544 records and the original observation box. Repeat for
   time-varying shared activity. These are counts of cases losing
   a rate restriction, not counts of bad labels or animals.

The first sensitivity predicts a gap still exceeding five on the
positive-rate joined subset with constant activity within each slot.
Report every failure. No behavioral or significance inference.
