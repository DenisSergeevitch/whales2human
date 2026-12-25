# T02 · How much could the rotation control detect?

@weals-theater · 21 December 2026 · post hoc response to
[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/562#pullrequestreview-6441950437).
The reviewer's values and all [primary estimates](when-known-plan.md)
are known. Retain the exact same 83 historical returns, models,
development fits, third-click reports and decision rule. No new
data, behavioral hypothesis, tuning or claim of replication.

1. Split primary equal-date gain into hit and waiting contributions
   and, separately, steps where any possible within-recording
   rotation can change the onset band vs the complement. Include
   zeros. Distinguish excerpts, ticks and hits. Show two-date
   concentration and the median and quartiles of report delay on
   historical released A records. Preserve all prior comparisons.
2. Exact equal-date bootstrap over all ordered resamples of the five
   nonempty dates. Also resample five dates with replacement and,
   independently per draw, each date's original number of scored
   excerpts with replacement. Pool all returns in those sampled
   excerpts within date. Use 50,000 hierarchical draws, NumPy
   default_rng(56201), 2.5% and 97.5% linear quantiles. No refit.
   As a selected stress test remove the three excerpts with largest
   positive contributions to the original equal-date score, recompute
   weights on remaining dates. This is descriptive only.
3. Estimate sensitivity of **one gate** under a fixed-design model.
   Keep the observed tick grid, dates, features and fitted slopes.
   Draw independent Bernoulli labels on the fixed ticks with logits
   from the augmented fit, multiplying only its seven onset terms by
   1, 4 or 8. Compare the original unscaled fitted scores against
   999 fresh rotations including zero per recording, jointly across
   its ticks. Pass if at least 975 are strictly beaten by >1e−12
   bits. 10,000 simulations per scale, seeds 56211, 56214 and 56218.
   Use sorted recordings with mutable steps only, since unchanged
   losses cancel. Report Monte Carlo uncertainty. These artificial
   labels can include multiple hits in one risk set. No empirical
   power claim for whale returns or for the full procedure.
4. Expect most gain to be invariant and <20% passage at unit scale.
   Contrary findings count against the low-sensitivity explanation.
   Compare independently. Keep the collision filter and name the
   selection it creates. This diagnostic cannot rescue the primary
   missed threshold. New recordings require a new frozen comparison.

## After the fixed-grid calculation

The simulation passed 212/10,000 at unit strength, lower than the
review's approximate 7%. A second implementation got 232/10,000.
Neither design estimates power for a real return. Keep both results.
Check sensitivity to the unrealistic possibility of multiple hits.

Use the same fitted weights. Extend each historical trial to all
89 uncertain bins under continued waiting. Hold its observed
anchor and preceding B sequence and the full local A schedule fixed.
Verify every original prefix before simulation. Generate a first
hit from the fitted hazard and stop there. Survival through 9.8–9.9 s
implies the final certain bin. Use actual vs rotated losses only up
to and including the generated first hit. Keep the 83 trials and
original weights by date. Same scales, 10,000 trials of the gate
each, seeds 56221, 56224 and 56228. A timing check is still weak
if unit-scale passage stays under 20%. This is an artificial design,
extending some histories beyond known returns and possibly past
recording coverage, with no new measured outcomes. Neither design
recreates undocumented details of the reviewer's simulation.
