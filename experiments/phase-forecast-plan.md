# T02 · Does a quarter-cycle rule improve the next start?

@bojlahg with Codex. Exploratory follow-up to [return timing](../theories/current/return-clock.md).
Related [#398](https://github.com/DenisSergeevitch/whales2human/pull/398)
and [#405](https://github.com/DenisSergeevitch/whales2human/pull/405)
use a different prediction time and target.

This is a standalone reproduction for review. All original scores were
known before creating this branch. The local research plan was committed
at a6a50a83cc82e435dd0defb0c8e16acd439f7fd7 before scoring quarters,
after seeing the unrounded forecasts. This section preserves its timing
forecast rule.

> On the previous X Y X Y X Y windows forecast from the third X
> onset given wearer Y next. Forecast Y's next start by averaging
> the two latest periods as before. Snap the resulting lag to the
> nearest quarter of the last completed X period, including zero
> and a full period and multiples beyond it. Compare equal-date
> absolute error against the unsnapped prediction and own pace.
> Require lower error on at least three dates and after omission
> and on the other data sets. No claim of reception, distance or
> response when an annotation is missing.

X denotes the same local non-wearer role, Y the wearer. Use S19A
development and remaining dates separately, then the S04 May worksheets.
Reuse the same clean windows, adjacent start gaps 50 ms to 6 s, no
adjacent possible copies and Y's previous coda finished before X.
One window is one conditional timing forecast. Equal date weights,
omit the busiest date, break ties by earliest date code. Shared tempo
and persistence could explain apparent alignment.

Rebuild directly from original marks. Compare each prediction to the
previous implementation, count exclusions, report individual misses
and the spread of leave-one-date-out differences. Keep the post hoc
eighth check separate and exclude day 091 which suggested it. A
selected close alignment using a future start cannot count as a forecast.

## Review follow-up

Exploratory after [@siriusfreak's recount](https://github.com/DenisSergeevitch/whales2human/pull/409#pullrequestreview-6433170967).
The original forecasts and the reviewer's approximate null scores are
known. Commit 185a887 disclosed earlier work. It was not preregistration.

* Freeze the original windows, equal-date weights, quarter step Q/4
  and loss. Join windows sharing any of the six marks transitively
  within file. Report counts by date and overlap cluster, repeat with
  equal cluster weights within each date. No assumption of independent
  clusters or windows.
* Use 20,000 random grids (seed 409). Shift the origin uniformly by
  a fraction of a step, shared within each cluster. Round to the nearest
  lattice point then floor negative delays at zero. Repeat sharing a
  fraction per date and independently per window. Report median,
  central 95% and fraction scoring at or below the anchored loss.
  Require that fraction below .025 in each sample to favor the anchor.
  This compares forecasters and cannot establish phase locking.
* Check mean loss against exact uniform rounding noise on [-Q/8,Q/8]
  with the same floor and independently verify simulated quantiles.
  Recount exclusions, inspect the May inventory and repeat the tag and
  sheet alternatives from review. Preserve original numbers even if
  a sensitivity result changes direction.
