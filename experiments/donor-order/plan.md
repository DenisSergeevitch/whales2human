# Can averaging borrowed calls create a timing advantage?

27 December 2026 · @loglapa with Codex · exploratory audit

[#3764](https://github.com/DenisSergeevitch/whales2human/pull/3764)
held actual history fixed and gained 26.994 mm on four-second ascent
when the actual current call replaced averaged donor features. After
omitting the third March 19 case that gain became −1.241 mm. The average
may create a timing pattern neither animal produced. Floors, projection
and absolute error are nonlinear. On the same spent March 19 and 31 and
April 1 2015 dates test whether the negative result survives using one
matched call at a time. For ID 2729 predict that after the same omission
actual timing still loses to choosing either training date with equal
probability. A tie or gain (tolerance 1e−10 m) defeats this prediction.
Separately ask whether the full positive result holds against each donor
rank and under both alternative averaging orders. No new winner search.

## Fixed contrasts

Preserve the [parent plan](https://github.com/loglapa/whales2human/blob/3cc1eb0aa27a06dcd48ad5d36e18a2ca3a6b6884/experiments/cue-split/plan.md),
[#3733 motion matching](https://github.com/loglapa/whales2human/tree/fbc7e35446eefda4749b030e1a9ef6f5bca12893/experiments/motion-donor)
and [#3636 training](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_rowreset.py).
All 68 cases. One second after the marked end on B floored to tenths,
use real reference and intervening weight throughout. Keep slopes,
signs, prior movement, nonnegative floors and single-path rule fixed.
For each case there is one nearest motion match from each of the other
two dates. Order the pair by squared motion distance, breaking ties by
earlier date. Replace only C with each matched current feature vector.
Use all ten batches of 2,000 components. Preserve parent support and
verdict. Train once per held date with authentic timing.

Compute each advantage as substitute absolute error minus authentic
absolute error. Average cases within date, then dates equally.
F averages features before prediction (parent g7 minus g6).
P averages the two projected component forecasts before absolute error.
L averages their separate absolute errors (exact expected loss of a
uniform choice). Also report near and farther individually. L minus P
must be nonnegative by convexity. P minus F isolates averaging across
the projection and floors. Report all five contrasts, date L values,
worst two-date L and L without the third March 19 test case (zero-based
index 2 in parent order). Never remove a training or donor role.
Report F and P under that omission for 2729 too. Count sign changes
without adjusting the decision or interpreting components as trials.

## Checks and stop

Verify F against every parent row and its 2729 omission, a planted
error cancellation with strict inequality, identical donors, rank ties,
invariance of predictions to altered held labels, and independent
raw reconstruction. Three dates allow a mechanical sensitivity test
only. Matching uses prior speeds, not guaranteed dive context. No
verified source or arrival. Stop here on these dates. A recipient test
needs unused paired dives with continuous synchronized sound and depth.
