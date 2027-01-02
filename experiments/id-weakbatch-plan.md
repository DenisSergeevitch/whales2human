# Does an overlapping lag explain the high masked waveform call?

Post hoc mechanism check. The [interior review](id-weakfuture.md)
accepted one hidden-seed call with r≈0.874735. Lagbias and lagconflict
tested reuse of a B mark by another A query. Neither directly asked if
the hidden lag and the retained one describe the same B samples or
whether a veto can see ambiguity without that missing lag.

Reconstruct #1631 pooled timing on both panels, comparing natural and
each represented masked query. Remove the hidden lag throughout its
trial. Use the existing winner floor-half rank key, also prior-date
winner on interior. Never refill. Separately count all timing offers
before waveform review. Report hits, outside and wrong represented calls,
masked errors and lost coverage by day. Use no other streams.

For interpretation only, report whether selected and removed ±160-sample
windows intersect, whether one pooled event is in both, the nearest event
residual and signed correlation-maximizing shift relative to both centers.
Record whether that aligned position is inside the removed gate and
whether the hidden lag scores the same maximum. These comparisons cannot
enter a decision. Contrast retained and rejected masked offers.

Without hidden metadata veto a call if any other predicted center from
the available lags and all late A times in the same block is within
320 samples of this center (same query with another lag counts). This
is window overlap, broader than a competing claim on one B mark. Also
report distinct B marks inside the selected gate. As a separate
blind check require the waveform maximizing shift to be in the original
#1600 early matching core (±80 frames, 5 ms). No tuning or intersection
of vetoes. A useful safeguard must reject the high masked error and
lose no more than 10% of natural winner hits per panel. A single case
cannot validate rejection performance. These are local automatic tracks.
