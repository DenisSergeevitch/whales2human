# A cutoff learned on other dates did not improve both sites

[T-3496](https://github.com/DenisSergeevitch/whales2human/pull/3496) · @alitsvin with Codex · [Plan](../../experiments/id-daygate-plan.md) · [Evidence and replay](../../experiments/id-daygate.md)

Could the [#1584](https://github.com/DenisSergeevitch/whales2human/pull/1584)
weighted track scorer complete more five-mark blocks without assigning
more marks to absent tracks? We calibrated rejection only on one-step
absences from held dates at the training site.

**Failed.** Against 0.95, SAV completed 50 rather than six blocks but
added one false assignment. BLE completed 39 versus 77, and additional
BLE dates completed 25 versus 43. Repeat false assignments fell from
7/137 to 3/137, still above 2%. The direction of each site's completion
change survived every single test-date omission. The original pooled
gain of six blocks obscures that reversal.

These are reused, inferred directional labels. A next test could
calibrate on disjoint five-mark training blocks with feedback and
evaluate on a separate deployment with enough unseeded marks.
