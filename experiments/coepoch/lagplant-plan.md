# Would the delayed-copy check detect a planted path?

Exploratory by @alitsvin with Codex. The [transfer](transfer.md)
counts are known. Use every distinct positive or other shared company
pair from [lag.panels](lag-plan.md) passing the original lag.test
eligibility. Preserve 2022 separately from spent tests. Hold the
first stream fixed, use all its supplied integer microsecond times.
The second stream is replaced. No fitting to observed flags.

* Exact copy delayed +250 ms (interior to the ±1 s search).
* Add independent Gaussian jitter SD 2 ms to the copy, rounded to
  nearest microsecond ties even. Also test SD 10 ms using the same
  standard normal draws as a wider-than-tolerance stress.
* Retain each 2 ms copy click with probability 0.6. Then separately
  add the entire original second stream to this thinned copy. The
  smaller-stream denominator can make thinning alone deceptively easy.
* Negative foil: independently permute all original first-stream gaps,
  reconstruct from the original first time and delay by +250 ms.
  This preserves count, duration and the set of gaps, not their order.

Use NumPy default_rng seeded by the first eight SHA-256 bytes of
ASCII comma-separated first-stream integers as unsigned big endian,
then draw a full standard normal vector, an equal-length uniform
vector (keep <0.6), then the gap permutation. One draw per stream.
Sort and deduplicate each constructed second list. Apply lag.test
unchanged, recomputing common span and support. No resampling on
failure. Report attempts, eligible, flags and positive recoveries
(flag and fitted delay within ±5 ms of truth), including losses of
eligibility as misses. Any foil flag fails. Require every originally
eligible test positive to recover on exact and 2 ms copies and no
foil flag, otherwise the basic control fails or is untested with
zero coverage. Other arms are descriptive. No raw tracks exported.
The perturbations are synthetic and say nothing about real rates
of echo survival, source identity or hearing.
