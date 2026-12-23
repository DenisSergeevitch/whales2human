# T-91 · Checks after the primary score

The [first plan](midpoint-plan.md) at `91013c1` failed. The
[primary replay](https://github.com/abarsegov/whales2human/commit/f4ca791f2de667145d9ce264cab1d2a846055d36)
gave 24.7140 ms vs 20.8105 ms on 140 calls. Two points need checking.
These are exploratory sensitivities on the same dates. Neither can turn a
failed forecast into a discovery.

1. Repetition gave just 17.2516 ms. Does the same one-quarter adjustment
   also hurt this stronger simple forecast? Change only the starting
   forecast to p. Keep the same 140 rows and equal date weights. Report
   the error and gain versus repetition, with a nonpositive gain a failure.
2. Of 48 missing marks, 46 have both primary forecasts. Bound the influence
   of missing outcomes using the distance between the predictions. If all
   46 had in-window continuations, the absolute error difference for each
   could range from minus that distance to plus that distance. Append these
   extremes within date and average dates. If zero is inside, even the sign
   cannot be guaranteed for that hypothetical sample. Do not impute silence.

Use the original command. Compute both checks separately from the case table.
