# Challenges after the grid

28 December 2026, after [the simulation](A.csv) and [its second archive](B.csv)
at 26e657fc4. A 1.5 h decay with f = .63 reproduces the **difference**
in B but misses both levels and within-tag persistence. A's 1.5 h,
.75 and B's 4 h, .90 are examples chosen **after** seeing the grid,
with the means close and all three checks inside the joint region.
They are illustrations, never estimates. No new search for a winner.

1. Repeat the auditor's suggestion and these examples on their own
   calendars with an independent covariance generation. Use a dense
   eigenfactor of exp(−|h|/τ) in each date, with independent residuals,
   2,000 draws. Check the sampled and expected uncentred common
   covariance by averaging products on the actual matched and displaced
   pairs. Compare the ideal pair 57 minutes apart to simultaneous values.
   Use the original score functions on a subset and compare **all**
   observed sign patterns to the two-sided test.
2. An exponential process has rough paths. Replace its correlation by
   exp(−(h/τ)²), a smooth process at the same 1/e decay. Test the same
   settings. Separately preserve the exact within-tag depth distribution
   by rank matching in each selected example with exponential covariance.
3. Keep the original decision rules. Challenge the examples with the
   contribution of short or influential records. In A omit 4405843,
   as on the page. In B omit one date at a time, flipping signs on
   the other eleven days. Report the range over omissions, including
   the smallest chance of passing and the extremes of the real scores.
   No treating the twelve omissions as twelve new tests. Use seed
   20031566 with one stream per archive and common random numbers.
