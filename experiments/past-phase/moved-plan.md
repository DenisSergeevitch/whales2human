# After review · Would a planted beat usually clear the score hurdle?

22 December 2026. [#1350](https://github.com/DenisSergeevitch/whales2human/pull/1350)
received design feedback at 13:27 UTC. Before seeing it we had
already run [the original test](plan.md), including the exact support
counts (97, 143 and 32 forecasts from 6, 8 and 7 minutes), and the
[2.2 ms calibration](calibration.md). Both are preserved at ce78560c.
The answer is inconclusive. This diagnostic answers the maintainer's
request for plants on displaced pairs. It cannot change the verdict.

* Same three S08 tables, clocks, tracking, cuts and model. Pair B
  with A from a file starting ±2, 3, …, 10 whole minutes away within
  date. Align within-file time. Use exact time differences, no wrap
  and no filling skipped files. Nominate anew for each shift. This
  breaks contemporaneous sound while retaining the measured rhythms.
  A whale can occur again in a later minute.
* Use 1,000 simulations (NumPy default_rng seed 1350). In each,
  independently draw one of the 18 shifts per date, then a uniform
  offset per nominated directed pair-minute. Keep these draws the
  same for sizes 0, 2, 3, 4 and 10 ms. As in the first calibration
  add size × cos(phase + offset) to the bounded responses in both
  halves, with a stable offset within each pair. Refit both forecasts.
  Keep predictors, tracks and eligibility fixed. This checks the
  fitted rule's sensitivity, without simulating acoustic detection
  or moving later click times in response to earlier ones.
* Report date coverage by shift, complete simulations and how often
  the original count gate passes. For complete simulations give
  equal-date mean gain, its 5th and 95th percentiles, and fractions
  saving ≥1 ms² overall and also gaining on every date. These are
  **necessary** conditions. Skipping the additional guards gives an
  upper limit on how often this simulation could produce a candidate.
  If even that misses at least half the time, call that size
  inconclusive regardless of support. An unscorable date prevents a
  pass. Repeated simulations are not new encounters.
