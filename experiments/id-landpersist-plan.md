# Does an early candidate path have the same delay later on 705?

The [#3618](https://github.com/DenisSergeevitch/whales2human/pull/3618)
geometry check used timing links to AMAR384. Here evaluate the
[705-only edges](id-landscreen-plan.md) on the 102 previously
selected #3536 queries. The earlier substitution counts and the
ambiguous link study are known. No new edge results seen.

Check each unshifted edge in the next 30 seconds. Freeze its signed
median lag and both axes as in the early screen. Assign new marks
on AMAR705 to the nearest of all its original directions within 3°
with [the same tie and thinning rules](id-landholdtime-plan.md).
Require at least six ordered one-to-one matches of lower minus higher
time within ±15 ms of the frozen lag, comparing against the later
higher train rotated ±10 s modulo 30 s without rethinning. Count
edges, eligible edges with ≥6 later marks per side, and passes per
date, also reporting queries with any pass. Compare original and
rotated pass counts on the same edges, expect more original passes
than either shift overall and with each date dropped. If fewer than
20 supported recording pairs on five days, describe only. This tests
persistence, not direct-path identification. A regular pulse train,
multipath and directional tracking bias can all yield persistence.

Also ask whether an incoming edge of an early candidate is less
likely for the designated 705 timing target than for other groups.
Measure this on each list against the expected fraction under uniform
target choice. Selection of unique timing links can deplete paired
directions among the targets even before any scoring.
