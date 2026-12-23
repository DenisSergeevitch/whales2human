# Post-result challenges to the overdue-beat study

21 December 2026. Exploratory reuse. Keep the first verdict and scores.
The first replay showed errors of 17.24, 20.16 and 19.48 ms for 154 targets.
Of 16 double gaps, 12 ended their row, the other four slowed. In 232
decisions we saw B continue 92/155 times after the deadline passed without
the A mark, 62/77 otherwise. These observations motivated the checks below.
They cannot provide confirmation. No changes to selection or the first test.

* **A small pull or a stable lag.** Did the fixed quarter-step overshoot?
  For each forecast evaluate the right derivative at zero of absolute
  error vs pull strength, with equal day weights, all and overdue-only
  (zero shift on timely). For target y, baseline x and displacement h,
  the slope is sign(x−y)h or |h| for x=y. A nonnegative slope rules
  out any gain at any common positive strength for the untruncated
  linear rule on this sample, by convexity. Only use [0,1/4] for valid
  original forecasts. Also try an arbitrary constant relative phase:
  project one period from b, i.e. b+P, instead of snapping to A's grid.
  Use the same quarter step, clip at D, compare to .8P and 1.2P. This
  tests a 1:1 pace, leaves n:m and changing lag open. No strength search.
* **Boundaries.** For every double gap with no remaining mark in its
  row, look up the very next same-role mark in this REC across row
  boundaries. Require a unique origin, no disputed credit and gap
  [.75,1.25]P since the return. Also for every eligible regular prefix
  ending its row, look for a double then an ordinary gap across rows in
  the same way. Report ambiguous rows and missing follow-up. Never use
  a different REC or equate a repeated label with a known individual.
  These are retrospective annotation checks, no new forecasts.
* **Timing or simply ending?** Score all decisions for one more mark
  in B's row. Hold out whole dates. Compare a ridge logistic forecast
  based on B position (2,3,4,5,6+), last gap, elapsed time and role,
  A position (3,4,5,6+), period, gap trend, elapsed time to t, time
  since b at D relative to Q, and number of row starts in [D−5 s,D]
  with that model plus the overdue flag. No interactions. Use all
  indicator columns unscaled, continuous variables standardized from
  training rows only (zero variance gives scale 1). Unweighted training
  examples, summed natural log loss plus half the sum of squared slopes,
  unpenalized intercept. Fit once on all S01 for descriptive sw103a.
  Report equal-day Brier scores, raw rates, by-date gains and refits
  dropping each development date. Treat any advantage as exploratory
  only. This predicts another annotation, not the production of sound.
