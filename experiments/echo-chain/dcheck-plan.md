# Independent replay of the held deficit test

@alitsvin with Codex. Reproduce [all 16 planned cells](deficit-plan.md) after the [spacing failure](rate.md). Use only the pinned generator with original and wider draws, both regimes, omission rates and speeds, all seeds 102256–102383. No parent-pass selection, real observations or source inference.

Take A's labelled groups in [3,27) and [33,57) seconds, requiring six per group in both periods. Keep abstentions in each 128 denominator. Compute exact 250000 µs triangular cost by prefix sums on sorted circular differences with periodic copies. Check against direct distances. From −2000000 through +2000000 µs in steps of 10000 take the lower median of all early minima. On late marks count the 100 costs ≤ the chosen cost at offsets k × 240000 µs for k=0…99, including ties. Warn for ≤5. Repeat with zero as origin.

Report eligibility, both warning counts, paired changes and worst single-seed omissions. Require ≥64 exclusive warnings with a strict advantage over zero and ≤12 two-source warnings per cell. Reused seeds are dependent.
