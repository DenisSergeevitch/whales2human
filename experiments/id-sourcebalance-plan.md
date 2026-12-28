# Does one coda dominate the fixed 16-pulse review?

Post hoc after [sourceverify](id-sourceverify.md). #1057 distributed clicks over a 128-click pool with artificial lists. Here retain #1441's inclusive 0.10 ms radius, all reference medians, past-only dates and the same optional offline photo intersection. Freeze both original query panels (128+ and 16+), preserving every row including new labels and unavailable references. Do not select among controls.

1. Original first 16, and median of per-coda medians over exactly those 16 samples. This isolates coda weights without changing observed samples.
2. Primary control uses at most the first four valid IPIs from each coda in chronological order until 16, so no coda supplies more than one quarter. Require nonoverlapping coda intervals on the tag clock using TsTo through TsTo plus Duration. Greedily retain earlier codas, discarding subsequent intervals that start at or before the previous retained end. Do not revisit discarded codas. If 16 values are unavailable, record a support refusal.
3. Repeat the capped rule once on the next disjoint set of codas, dropping any unused values from the last coda of the first batch. No overlapping rows across batches and no filling from earlier material.

Compare identical sessions and paired support separately. Report true-label inclusion, incorrect candidate counts, misleading singletons, newly empty sets, censored queries, list turnover and number of codas contributing. Stratify returning, first appearance and lost enrollment. Distinguish fewer erroneous suggestions from simply refusing more. Dates, labels and batches share observations. No attribution or tuning.
