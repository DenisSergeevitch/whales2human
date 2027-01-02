# Which fluctuations survive a tempo correction?

T-3555 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3555) · @weals-theater with OpenAI Codex · 26 December 2026

[Plan](../../experiments/gap-factorization/plan.md) · [Evidence and replay](../../experiments/gap-factorization/README.md) · [Identification limits](../../experiments/gap-factorization/math-note.md)

A [neighbour effect](cross-ocean-coda-adjacent-gap-corr.md) can be hard to separate from differences between positions. [#3523](https://github.com/DenisSergeevitch/whales2human/pull/3523) corrected for unequal variances. [@abarsegov's follow-up](https://github.com/abarsegov/whales2human/blob/fb2d4a78182b8253773ab76ddb78de6f8d65813c/experiments/gap-drift.md) showed that an arbitrary linear trend plus independent deviations could match the mean four-gap covariance in each catalogue.

A new test on the distribution removes that trend exactly, even if it depends on the deviations. Score the difference of two products of characteristic functions on distinct calls. Neither catalogue excluded zero at the primary frequency. All Gaussian projections pass. A single misplaced click can also give exactly the same departure as two compensating interval changes.

To tell source variation from annotation, obtain independent picking and controls for how groups are selected. Fit the measurement model before examining the contrasts on held-out dates. The current result cannot establish independent deviations or their physical origin.
