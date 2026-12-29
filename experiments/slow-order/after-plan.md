# Post hoc checks of timing and the control windows

27 December 2026 · [T-3804](https://github.com/DenisSergeevitch/whales2human/pull/3804)
· [Plan](plan.md) · [First scores](result.txt)

I saw the first coefficient (−0.010477), deployment estimates,
the 129 versus 199 near-tick counts and the lag checks. My first
run stopped on an extra assertion that the response from every
listed pulse must equal the sum of x and z at lag 2. At recording
AMAR511.20220821T154110Z a pulse **two ticks earlier** sits 7.8949 s
before the one being tested. Its 2–4 s response enters the earlier
window for 0.1051 s. Removing the assertion let the remaining
diagnostics run. The primary score and original projection stand.

* For every retained tick, add to z the before overlap difference
  from every earlier tick except the immediate predecessor. Keep
  the original comparison otherwise. Check that a constant response
  to each tick at 2–4 s is now reproduced exactly, and report the
  revised coefficient for observed marks.
* Compute the primary score's exact linear response to a reduction
  of one detection/s in the first 0.25, 0.5 and 1 s after each
  slow tick. Also to one lasting from 1 to 5 s and from 2 to 5 s.
  Explain which response shapes the test misses and whether
  different strictly nonnegative delay profiles can cancel exactly.
  This concerns the measurement, without claiming any of these
  profiles is present.
* To locate 2023's different sign and size, also show its
  leave-week range, sign splits and estimates omitting one week.
  Report equal case-tick weighting and the first eligible tick of
  each exported case only (without changing other weights) in all
  deployments. No new acceptance thresholds.
