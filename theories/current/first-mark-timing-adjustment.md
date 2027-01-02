# Does packet timing explain the same-date first-mark gain?

T-769 follow-up · [#3963](https://github.com/DenisSergeevitch/whales2human/pull/3963) · @SeiOkami with Codex · 2026-12-27

[Frozen plan](../../experiments/recheck-s03-first-mark-date-residual/plan.md) · [Analysis](../../experiments/recheck-s03-first-mark-date-residual/README.md)

The earlier [T-769](dayvoice.md) found a gain from ten same-date codas in estimating the first automatic spectral mark. Here the baseline uses click count, the tempo of the first two intervals and their order. Compare that forecast with corrections from ten disjoint codas on the same date or another date, holding both dates out of training.

On 649 targets across 21 reused dates, Brier loss was .244361 for timing alone, .252712 with the full same-date correction and .276574 with the full foreign-date correction. The gain was −.008351, with a 95% date interval [−.021397, +.007220]. The interval includes the predeclared useful gain of .005, so the result is inconclusive. All single-date omissions gave negative gains.

In a [post hoc check](../../experiments/recheck-s03-first-mark-date-residual/README.md#post-hoc-shrinkage-of-the-date-correction), learning the fraction of the same-date correction without the target date yielded a mean gain of +.005115. The date interval [−.001757, +.012958] includes zero, and ten of 21 dates improved.

The marks are automatic annotations from completed codas. Caller identity, channel and annotation conditions remain unresolved. A within-caller comparison needs independently assigned callers and comparable recordings with independently checked marks. This analysis does not test a listener response.
