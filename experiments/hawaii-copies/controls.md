# Additional control before alignment

27 December 2026 · Following the [first plan](plan.md), after writing
the optimizer and checking a two-mark toy case but before any survey
or implant scores. No change to the planned fit, thresholds or decision.

A further search found three relevant studies. [T-2497](https://github.com/DenisSergeevitch/whales2human/pull/2497)
by @Shalimov04 caught more planted copies at the cost of rejecting
independent pairs when trying eight slopes. [T-3719](https://github.com/DenisSergeevitch/whales2human/pull/3719)
by @ormeilu found synthetic growing copies passing a newcomer test
elsewhere. [T-3742](https://github.com/DenisSergeevitch/whales2human/pull/3742)
shows that hearing only one path at a time can evade a drift screen.
Such alternation need yield no repeated marks at all. These are direct
reasons to separate the exact fit from prediction and check unrelated
moments as well as error recovery.

For each minute used for planting, keep the same A. Take B from the
first pair by numeric IDs of a **different** eligible minute of that
date starting at least 90 seconds away. Choose the minute with B closest
in total full-minute mark count to the original B, breaking ties by
filename. If none, report that loss. Remove its marks within 12 ms
(strictly less) of A, then report losses of the count screen. Keep the
original selection labels frozen as for planting. Score the remaining
pairs and all three joint quotas. Shared ocean conditions, animals and
reuse of donor minutes remain possible, but a common emission under
this lag model is excluded by the file separation. These are descriptive
false warnings and a check for overfit at the weaker thresholds.

Implementation details for planting. Use Python's random.Random(2848)
in sorted filename order. For each minute use the short then long
noisy plant, consuming one random() loss draw then a randint(−700,700)
jitter draw per mark even if lost. Round implanted times to nearest
microsecond with ties to even. Check collisions against all A marks
in the constructed pair. Ignore lines not used in the pair. For phase
controls treat ± as applying to all six offsets.
