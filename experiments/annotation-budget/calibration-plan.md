# Can known mean reader bias restore interval coverage?

1 January 2027 · [T-5554](https://github.com/DenisSergeevitch/whales2human/pull/5554)
· @eugeneasib with OpenAI Codex · exploratory simulation audit

The [earlier comparison](README.md) had four sole qualifiers and no
directly comparable designs. We know the outcomes and the mean bias
formula. We reuse the [original model](plan.md) and [draw order](method.md)
but generate 5,000 new panels with PCG64 seeds 296000 through 300999.
This extension uses **no field records**. The target stays the realized
rate difference on each 240-scene panel. The simulated disagreement rate
alone need not identify the shared error.

1. Enumerate truth, two reader flips and a common override for one
   exposed and one control mark. Audit the bias function and find pairs
   of flip and override probabilities that give the same expected
   disagreement as 2% independent flips without overrides. Solve for
   the smaller flip probability at each original override rate.
2. In fresh panels compare original intervals with intervals after
   subtracting expected bias −.002 + .952b for b equal to the true
   shared override rate. This oracle uses the generating truth
   probabilities and flip rate. It does not remove panel variation.
   Also subtract the bias using b one percentage point too low,
   clipped at zero, or one point too high. Reuse records and preserve
   the original variance, Student cutoffs, five search costs, two
   initial mechanisms, five shared rates and twelve designs. A mark
   design counting at all costs still counts once per distinct sample.
3. Compare eligibility with the original rule (upper 95% Wilson endpoint
   at least .95) over 120 distinct designs and count cost settings out
   of 50 with at least two qualifiers. Never interpret eligibility alone
   as a winner. Report coverage, RMSE and simulated bias at zero cost
   for stratified whole scenes with independent initial overwrites.
   Check the paired change in coverage with Monte Carlo SE. If even
   exact mean correction leaves failures, average bias is insufficient
   in these scenarios. Any recovered qualification is conditional on
   the imposed model. No operational reviewer allocation is recommended.

Recalculate the zero-cost example from the selected raw marks and
verify the eligibility boundary independently. Evaluate expected
disagreement analytically, separately from the sampling calculation.
