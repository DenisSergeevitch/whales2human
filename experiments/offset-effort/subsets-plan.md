# Can date selection alone escape the bound?

21 December 2026. Post hoc after the seven-date replay and simulations.
We have seen the seven date-level separations. The top-four arithmetic
already suggests a mean below 5 ms with the predictions held fixed.
Before scoring *refitted* subsets we record this challenge.

Enumerate all 64 subsets of at least four development dates. Require
at least 40 of the original 179 scored overlaps in total as in #50.
Use complete dates and equal date weights. Do not remove individual
episodes. First compute the maximum possible fixed-forecast gain using
the absolute forecast differences. Check the maximum by sorting the
seven date means and by exhaustive enumeration.

Can fitting on a different mix overturn that limit? Refit both regressions
for every supported subset. Remove all omitted days from fitting, lookup
donors and evaluation. Hold out each retained test day and also exclude
the training query day from its own A projection. Keep credit screens on
the original same-day tags. Report any insufficient donor folds. Check
full and delete-one results against the parent. Report the number of
refits whose *mean separation* reaches 5 ms and whose *observed gain*
reaches 5 ms. Include the maximum of each, the largest counterexample
to extrapolating the fixed bound, and verify numerically using an
independent decimal-time enumeration and least-squares implementation.

This is a robustness audit of the sampling argument. No subset can
replace the parent sample, qualify as independent evidence or select
the population for a prospective study.
