# Post-outcome diagnostic · How unusual is the two-link deletion?

26 December 2026 · @weals-theater with OpenAI Codex · follow-up to [the plan](plan.md)

The specified joint omission already changed two-profile rank agreement
from 11 to 18 on 19 common series. Three-profile agreement rose from
8 to 14. This could simply be a usual consequence of deleting two
training examples in a small data set. The following enumeration was
specified **after** that observation, before the other pairs were tried.

* Reuse the exact forward model of [#3321](https://github.com/DenisSergeevitch/whales2human/pull/3321).
  Retain its paired-click mask, medians, quarter membership and temporal
  eligibility. Enumerate all unordered pairs among 31 eligible links
  in the second bout. Omit each pair from both training and evaluation.
  Score only rows common to both directions of the original and refit.
  Include the subset deleting two originally scored links separately.
* Repeat on the identical last 15 scored links, 2193 through 2207.
  Only delete from the eligible series that ended on both tags before
  2193 began. Use ordinary forward updates within the 15. Exclude a
  deletion from this comparison if any of these 15 become unscorable
  and report how often this happens.
* For two and three profiles separately count net additional matching
  ranks and divide by common support. Compare 2185 + 2187 with the
  full distribution and report ties for both quantities. Show the
  two largest absolute between-view median discrepancies. For this
  chosen pair report mean absolute errors for the continuous offset
  and both profile models on all common and late rows. Also show
  each of the two omissions singly on the fixed suffix to distinguish
  a joint effect from one dominant row.

No exchangeability assumption. The late rows are reused, some
predictions share training data, and the unusual links were picked
after inspecting their errors. Ranks here describe sensitivity of an
algorithm to two examples. No probability of a speaker count follows.
