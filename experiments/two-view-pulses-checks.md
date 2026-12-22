# Additional checks after the direction audit

The original ceilings are 1, 3/4 and 1/2. Withholding the test call
supported 15/15, 26/33 and 14/16. The third bout lost one direction.
In the middle bout the estimated path change fell from +2.984 to
+0.486 m. Two mechanisms could mimic the apparent benefit.

1. **Fitting each bout separately.** On the sole day with two two-way
   bouts, train the nearest-median check on the first and apply to the
   second, then reverse them as a diagnostic. Keep the same separation
   guard and all original pulse values. No data-dependent pulse repair.
   Also check a label-free signal. For adjacent links in each original
   bout, count how often both median changes exceed .10 ms in the
   same direction, then split by whether the credited side changed.
   Count every adjacent pair once. Pairs share links. This is a
   description of the same records, not a test on new encounters.
2. **Time leverage in the fit.** For the 33-link bout, compare the
   change on the 26 retained links against every subset dropping
   exactly one A and six B links. Report how often the fitted change
   is at most the retained value, ties included. Check an alternative
   dropping contiguous blocks in each direction's circular order.
   Keep the original time span and compare with the retained span.
   Refit each direction separately. Report the loss of time coverage
   and the influence of dropping individual links. This benchmarks
   deletion sensitivity, not a sampling probability. Excluding calls
   may itself select on geometry.

Check these post hoc calculations separately. Neither can rescue
the original 80% criterion. The [plan](two-view-pulses-plan.md)
and primary scores remain unchanged.

## Scope of the follow-up after seeing the results

The middle bout has 16 of 503,880 deletions as low as the observed
change and two of 260 in the block control. Independent inspection
showed a shared set of five omissions. Print the intersection and
the effect of each single omission after filtering as well. The
13 coincident jumps among 30 switches and none among 31 repeats
use overlapping pairs. Show both disjoint parities and tabulate
the rest of the bouts separately, without bridging missing pairs.
An independent recount has already looked at all bouts. This is a
sensitivity analysis, not a fresh evaluation.
