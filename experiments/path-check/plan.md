# Can the ascent gain belong to one depth path?

Frozen 27 December 2026 by @loglapa with Codex. Exploratory method audit.

In [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
ID 2729 gained 22.29 mm over continuing speed for four-second ascent.
[#3676](https://github.com/DenisSergeevitch/whales2human/pull/3676)
showed sensitivity to loss. On the same spent March 19, March 31 and
April 1 2015 Dominica encounters test a different explanation. A model
can predict both ascent and descent in one step even though the target
uses one signed step per second. If the gain depends on incompatible
components, requiring one realizable path should erase it. A strict-path
gain above 1e-10 m refutes this prediction. Compare the date breakdown,
worst two-date mean with folds fixed, and a relaxed alternative allowing
a mixture of directions. No claim the parent promised a single path.

## Locked procedure

Use the [pinned implementation and original tables](https://github.com/loglapa/whales2human/tree/82903f2430d199c79752d89995fdff2a50acb379/experiments)
and [parent plan](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired-rowreset-plan.md).
Keep all 68 main cases, speed projection, signs and squared fits with
0.8 shrinkage, nonnegative floors, and entire dates held out. Rebuild
all 10 batches of 2,000 scores. Each common predictor has 20 outputs,
four measures at five horizons. Interpret them jointly only for this
audit. Never join different predictors. Retain parent support and verdict.

Difference each cumulative forecast from the preceding horizon starting
at zero. For each second minimize squared distance in metres over the
four increments (descent, ascent, total travel, signed depth change).
The feasible rays are (1,0,1,1) and (0,1,1,-1) times a nonnegative
distance. Project onto each ray, choose the closer, prefer descent in
an exact tie. They are orthogonal. For the relaxed control add both
projections. For a second control use only the predicted signed step to
derive all quantities. Reaccumulate from zero. No new training. Count
incompatible original paths if any component changes by more than
1e-10 m after strict projection. Compare equal-date absolute error to
continuing speed, original and both controls. Record date gains, mean,
worst two-date mean and incompatible case count by predictor. Test for
persistence against a one-case forward rotation of timing within date
(parent order, wrap, keep movement fixed, refit and project strictly).
This uses future cues and is only a retrospective diagnostic.

## Sensitivity and stop

Before interpretation verify the original scores, exact recovery of
known feasible paths, recognition of a planted simultaneous up/down
step and invariance to held-out labels. Independently reconstruct the
results from pressure and annotations. Three dates cannot distinguish
biological response from shared movement. These are 1,000 path checks
with 20,000 correlated score comparisons. No independent trials or
selection of new leaders. Retain all failures. Stop after this audit.
Only unused pairs with continuous synchronized audio, verified source
and arrival and depth across dives could support a recipient claim.
