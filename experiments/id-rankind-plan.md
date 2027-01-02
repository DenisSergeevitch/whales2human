# Independent replay of rank and deletion stability

@alitsvin with Codex. The original 22/22 and 13/21 agreements
([#3321](../theories/current/paired-profiles.md)) and influence of
two earlier examples ([#3327](../theories/current/pulse-anchor.md))
are known. Check the [rankhold](id-rankhold-plan.md) implementation,
without its code or another fit helper.

Reuse [views.prepare](paired-profiles/views.py) with default 1 ms
timing masks on the two sw090a/b bouts of March 31, 2015. Require
at least three valid matched IPI ticks on each side per series. Take
separate medians. Preserve prepared order. For each eligible current
series use only eligible same-bout rows whose ends on both sides
strictly precede the respective current starts. Require ≥9 training
rows and feasible three-group partitions separately on both sides.
Any partition cuts sorted medians only between unequal neighbours
and requires ≥3 rows in every group.

Per side take the two-group partition minimizing summed absolute
deviations from group medians, earliest cut on ties. Use integer
arithmetic in quarter ticks and prefix sums. Rank the unchanged
current median by nearest centre, low on ties. Independently refit
each side omitting every subset of one or two original training
examples. Only two groups required on refits. Stable through k means
all fits after at most k deletions exist and preserve the original
rank. Compare original and both single-side and joint stable counts,
high calls and mismatches among accepted rows to the other unchanged
rank. Report withheld agreements. No margin comparison or model tuning.

Hash ASCII records in evaluation order without header, comma-separated
integers bout (1,2), within-bout zero-based eligible test index, low=0
or high=1 for a,b, stability bits for a,b through one then through two
deletions, LF after each record. Any digest disagreement fails the
replay. Share only aggregate tables and digest. Same-day shared timing
masks preclude independent replication or animal identification.
