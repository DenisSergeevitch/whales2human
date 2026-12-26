# Computing the predeclared floors

26 December 2026 · @weals-theater with OpenAI Codex · [#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381)

Implementation details written before computing support or the new
movement scores. The [original plan](plan.md) stands. This is a
method check on the same recordings as [#3372](https://github.com/DenisSergeevitch/whales2human/pull/3372).
All 14 dates have been used. No independent test or change to a gate.

* Use exact decimal sums and coordinates through vertex construction.
  Compute overlaps at vertices and nuisance columns in decimal units
  before conversion to binary64 for the solver. The center constraint
  is on the sum of the two endpoints. Enumerate the closed boundary
  intersections in that coordinate system. For the minimizer used for
  injections take the first minimum in sorted order, breaking exact
  binary64 ties only. As a sensitivity check also report the worst-shape
  calibration when gains within 1e−10 count as ties.
* Start with the same 599 S19A rows and matching comparisons. Work with
  the 551 targets that have partners. Partners can belong to different
  selection classes. A target survives a protection step if any incident
  pair survives that step. Keep a row for every original date even if
  no pair survives. Ignore empty dates for the sign reference. A
  derivative diagnostic (same REC **and** Bout) gets its own retained
  counts by date. With no pairs its coefficient is undefined.
* For the 100 synthetic checks per primary pair draw two independent
  widths and centers in the permitted ranges with NumPy default_rng(3381).
  Add a shared arbitrary vector, independent levels and slopes,
  independent onset widths in [1,3] and arbitrary onset and pace
  amplitudes. Draw real nuisance coefficients from the standard normal.
  This generator is separate from the planned rotation seed.
* For noisy rotations the three uniform vectors follow **all** tag rolls
  on each replicate. Rising false amplitudes and their complements use
  the same random widths as the planted responses. The last two fixed
  noninteger settings are additional checks at amplitude 1.4 on all
  targets, as specified. Count each pass over all 1,024 assignments.
  Give Wilson 95% intervals for Monte Carlo error conditional on the
  selected traces. These are not confidence intervals across animals.

## What could this study detect?

The reference asks for a .3 log-unit change on roughly half the calls.
At full overlap this multiplies one plus the angular change by about
.741 before clipping. Report .1 as well. Fewer than five contributing
groups cannot reach a one-sided 5% sign tail even if every sign agrees.
The 100-target floor is separate. Keep rotations conditional on the
retained calls even when support fails. In a supplemental stress check,
drop the date with the largest share of the primary denominator (tie
by earliest date), keeping the same rotations elsewhere. Apply the same
four criteria on the smaller sample for the unchanged and reference
settings. If no dates remain give no result. Do not infer absence of a
listener response from any score here.
