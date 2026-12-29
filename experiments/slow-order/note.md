# Implementation conventions before any outcome counts

27 December 2026 · [Plan](plan.md)

* Print raw totals of P and B at each time, the two immediate
  counts, and total exclusive and shared seconds. Also show the
  weighted A, C and Y per weighted exclusive second by sign,
  rebuilding weights within each sign. With only one sign,
  x and δ are collinear, so no full regression there.
* The lower bound and deletion rule apply to the combined
  primary β. Each separate primary deployment must give positive
  β, as must the slope on x for combined A on x and δ.
  The mask diagnostic is a weighted count difference per
  opportunity. For the single-case check count cases in the
  full exported bout, including all its directions.
* Rebuild the hierarchy after selection or a deletion. For the
  mark-removal check count lost cases among contributing cases,
  report the mean, and skip and report any rank-deficient run
  in the affected variant. All planted calculations condition on
  the exported directions, and include cadence-filled slow times.
* Test rank by singular values with cutoff 1e−10 of the largest.
  The support gate concerns the combined main model, its weekly
  deletions, both primary deployment fits, and the two-column
  combined post fit. Other fits are descriptive.
