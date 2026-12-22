# Where did the other 52 pairs stop?

Exploratory follow-up to [#988](https://github.com/DenisSergeevitch/whales2human/pull/988).
We already know the original offsets, 41 incomplete pairs, 11 single
combinations and one challenged pair. This addendum precedes the new
diagnostic. There is no fresh date. The [original rule](may-arrival-order-plan.md),
including its selection and failure conditions, stands.

1. Reopen the same unfiltered S04 FLACs. Check complete and nonzero raw
   windows separately from isolation. Locate the blocking mark for each
   collision (any listed click within 20 ms of any of the first three).
   Never score an excluded row. No other channel, substitution of later
   clicks, resampling, realignment, denoising or new cutoff.
2. Rebuild the May 20 floor from the same 604 displacements. For each
   eligible row enumerate **all** 1,171 offsets. At each click keep offsets
   strictly above the frozen floor, normalized exactly as before. Intersect
   the three sets. Check against the original best and rival. Can any
   two passing offsets be more than 120 samples apart, even if neither
   is the selected best? That would flag a limitation of the search,
   without qualifying a pair by a new rule. Check whether a single click
   already precludes such a pair or whether the intersection does.
3. Partition the 53 cases by the first blocking step, by date and by
   role. On complete combinations also report whether the best measurement
   agrees with the sheet on sign and the two prior windows. Do not
   count a lone measurement as an alternative. Show the closest pair and
   the closest approach to the second-choice threshold among single
   combinations. Check which shifted controls coincide with another mark
   in the displaced first search (±600 samples), without removing them.
4. Verify the partition and feasible sets separately from raw samples.
   Only a discrepancy with a reproducible, fully qualifying alternative
   can change the original count. Otherwise report the ceiling for this
   test and what is still unknown about physical arrivals.
