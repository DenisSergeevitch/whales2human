# T02 #1551 · Decisions after the first score

The [plan](partner-ending-plan.md) stays fixed. On 253 later forecasts,
context scored 85.063 ms and both openings 95.437 ms. Early figures
were 69.250 and 62.867 ms. Some positive intervals in the release
were only microseconds apart. Keep these numbers and label all
diagnostics exploratory.

- Rerun with all gaps in both calls at least 20 ms, in train and
  test, and separately with no other row's mark within 8 ms of a
  prefix or B's last mark. Neither threshold establishes a caller.
- Report all runs at 7 and 51 neighbors, cue weights .05 and .15,
  ±50 ms role shifts and a 100 ms guard. Use 21 neighbors otherwise.
  Count A openings already complete at B's start. Check continuing
  Bs, A still marked after B starts and clear credit separately.
- Compare each later A opening to all *other* openings in its REC
  and ordered roles that fit the observed time budget, averaging
  over donors per target before dates. This checks specificity even
  if adding dimensions alone makes the forecast worse.
- Try a different model. Use ridge regression on early pairs to
  correct the broad B-only median in milliseconds. Use early
  leave-date-out medians for the training residuals. Standardize
  in training. Penalize slopes by 100, leave the intercept free.
  Compare B and context features plus the median to the same set
  with A gaps and four A-by-B log-gap products. Floor at zero.
  This lets a weak cue have little influence.
- Examine two-tag coincidences, ±24 ms May peak controls and
  movement before A and at forecast time. No change to the primary
  decision rule.

After seeing 696 strong peaks at the May marks and 712 at +24 ms,
also recompute the annotated test using the strongest first
difference in ±4 ms at both offsets on all retained May calls.
Keep all roles fixed. Check for changes in eligibility, duration
and forecast error. These searches depend on annotation times.
