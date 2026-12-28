# Does combining the two reviews buy more than a larger waveform list?

Post hoc complementarity audit. [Weakspectrum](id-weakspectrum.md)
already fixes the same-volume spectral and waveform sets in each
file. Their union necessarily contains 179 hits in 181 calls on
transfer and 55 in 55 on interior. This is an adaptive budget because
overlap determines how many calls survive. The unknown comparison
is what single rankings recover with the same number of slots.

1. Keep the union unchanged. For each file match its size using the
   original winner correlation, timing gap and a local-only spectral
   priority. For that last ranking order timing calls by agreement
   with the nearest A spectral template first, then smaller distance
   to the timing winner's template divided by its radius. Require
   positive radii. This extends the original binary veto while keeping
   all passing calls ahead of failures. Break ties by time then index.
2. Separately freeze floor(50%) and floor(75%) of original timing
   calls within each file. Rank the original frozen sets by number
   of votes (both, exactly one, neither), then by winner correlation
   and earlier time/index. This priority truncates or fills the union.
   Compare to the same three single rankings at each fixed count.
   Neither rule uses outcome or membership to select calls.
3. Keep panels separate. Show correct calls, wrong represented and
   outsiders, hits lost from timing, and paired hit gains and losses
   against each single ranking. Report files, dates, omissions,
   initial coverage and unsupported dates. Require strictly more hits
   and fewer outsiders than winner through every omission in each
   panel for a robust advantage at a given budget. No choice among
   budgets. The priority uses full-file review votes and is offline.
   Previously seen labels are automatic tracks, without source truth.
