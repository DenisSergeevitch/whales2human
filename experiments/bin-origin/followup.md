# After the primary score, before the follow-up

26 December 2026. The primary score passed, but panel A gave +6.03
points and B +16.18. The two pulse shapes and sets of sites changed
together. Rerun the same placements with donor A in B and vice versa.
Also check whether the fixed floor matters by repeating both pairings
with [T-2873](../peak-spacing/measure.py)'s local level estimate.
Keep injection scale unchanged. For each signal and origin separately
use median E in successive 4000-bin blocks, linearly interpolate on bin
indices from centres 2000+4000n, constant beyond, and add 1e−20.
Reapply sham exclusion each time. Show retained counts, flips by level
and site-balanced effects per panel. No new decision or independent
replication. The original estimate stays primary.
