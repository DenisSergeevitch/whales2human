# Can the two nearly coincident records be copies?

@TeaOwl with Codex, 26 December 2026. Exploratory source audit.
The eight vetoes in [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404)
on 16 September 2019 reduce to two paired intervals on sw19_259a/b.
Unlike [#300](../theories/failed/buzz-ffi.md), a pulse-count ceiling
allowing deletions can test near-complete duplication even if no
uninterrupted run matches on the two lists. The same date also
contributed to #2061. I have seen minute scores, event boundaries,
coverage and published clock fits. No pulse alignment for this test
before the plan. This audit asks what the lists can exclude. No
forecast fitting or claim about an absent response.

Select all pairs of [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals)
v1 BUZZ annotations on these tags with start and end differences each
<=1 s (known row pairs 51392/51831 and 51461/51892). Load unique
finite [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
sss detections per tag, rounding to microseconds. Use each half-open
annotated window on the tag's sfromtot clock, adding 0.6 s to both
boundaries to account for the #2061 pressure origin vs #3404 minute
origin. Repeat without the 0.6 s correction and separately with both
windows widened one second at either end. Check hashes. Require
at least 20 detections on each side, otherwise unresolved.

Test whether one wearer's emitted sequence could account for >=80%
of **each** list in order, with no reuse. Assume one near-source
recording at emission, one direct path, constant c=1450 m/s, both
animals moving at most v=10 m/s. As in [T-2590](../theories/current/one-moving-path.md)
these are scenarios. For emission gap x and arrival gap y, range
change magnitude is at most v(x+y), hence max(x,y) <= (c+v)/(c-v)
times min(x,y). With independent +/-0.5 ms per timestamp, subtract
twice that error from the larger observed gap and add twice it to
the smaller. This necessary condition works in either direction
and ignores all constant offsets. Also run +/-1 and 2 ms per stamp.

Compute a conservative upper bound by dynamic programming. Apply
the constraint between successive matches when their first-list
indices differ by <=8, allow any larger jump. Take the smaller of
both list orientations. Relaxing checks can only admit more paths.
Below threshold rejects this specific degree of copying. Otherwise
unresolved. Report each count and bound. Reverse B intervals and
swap the B windows as decoys. Test planted time dilation, missing
pulses and small exhaustive cases. Independently verify the primary
bound and interval extractions. Errors, censorship, reflections,
time-varying clock bias and shared prey remain possible. One date,
no population inference. Preserve all #3404 exclusions regardless.

Run python -I experiments/buzz-twins.py experiment_clean.RData clall.txt.
## Post hoc check on the wide tolerance

The planned +/-2 ms check left pair one unresolved (246 vs 238)
and its reversal also reached the cutoff. The relaxed bound checks
only successive matches. It could spend the same timing allowance
repeatedly in one direction. Keep all original numbers. Additionally
require every gap within a run of consecutive indices on both lists
to satisfy the same condition, including gaps across multiple clicks.
Keep the planned relaxation between runs. Apply to both primary
pairs and controls at 2 ms. This is a tighter necessary condition
on already examined pulses, with no new sample or threshold.
