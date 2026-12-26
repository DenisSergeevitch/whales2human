# Which historical component benefits from new labels during a season?

Local exploratory replay for @alitsvin by Codex. Local calfseason
(70d11c02e) exposed 66 frozen versus 95 daily peer hits after 2005,
with 28 of that difference on May 4, 2008 for 5979. [#1275](caller-by-type/plan.md)
tested closed-gallery year transfer. Here cross all three update
switches, including interactions. No new data, caller validation,
behavior, listener or real-time inference. Local prior-work search.

Keep the exact 4,116 S24G calls and 78 calendar dates from calfseason,
Excel days since 1899-12-30. Primary 2007–10, 2005 cold start
separately. For each year initialize every method from the identical
previous-year-end history built with daily pre-date predictions.
Each switch is frozen at January 1 (0) or updated after every strictly
earlier date of this year (1). Report all eight T/U/I combinations.
Reinitialize independently each year. Training never uses query-day
labels. Keep invalid queries for coverage. Require 3–10 clicks,
positive duration and gaps at four decimals and no same-day gap-vector
duplicates including unnamed rows for valid inputs.

* T: unique Euclidean nearest type by click count from earlier
  non-noise valid calls except pooled, including unnamed. Average
  daily mean gap shares equally by type. T updates require types
  and pooled status.
* U: unique Euclidean nearest unit using normalized histogram of
  other valid calls that day by count and predicted type or missing
  token. Earlier unit profiles average daily normalized histograms
  equally. For current-year updates, use predictions frozen before
  each historical day under that run's T schedule. No new manual
  types needed by U, only earlier units. Withhold on tie, no history
  or empty context.
* I: named templates average earlier daily mean gap shares per
  four-digit nonzero ID by supplied historical unit, manual
  non-noise type and count. Updating I needs historical labels for
  named calls even if T or U is frozen. Match selected unit, inferred
  type and count, requiring two candidates and a unique Euclidean
  nearest template strictly within half its nearest rival distance.

Compare correct and wrong named offers, pooled 6070/6068 mistakes,
unscored 0/59871 offers, refusal reasons and missing history.
Report each year and omission, daily counts, and omit May 4, 2008
as a known influence check. Attribute exact changes by all nonempty
factorial contrasts relative to 000, splitting each interaction
equally among participating components for average marginal effects.
Inspect all four conditional changes per component. Call a component
consistently helpful only with more hits and no additional named or
pooled errors in every background and evaluation-year omission.
Verify 000/111 against calfseason, including errors and coverage.
Run python3 -IB experiments/id_calfupdate.py ../inputs
experiments/id-calfseason-dates.csv
