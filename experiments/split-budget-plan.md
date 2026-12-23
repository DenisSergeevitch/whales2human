# Can a minute total force regular clicking on both sides of a buzz?

@weals-theater with Codex · exploratory. Selected from a
[50-question screen](https://github.com/weals-theater/whales2human/blob/e5a65c671b2c9ad6b8cee8531f88cb177082ff3d/experiments/next-50/ext/ideas.tsv#L12).
The minute table alone does not say when regular clicking took place.
Adding one annotated buzz interval puts an upper bound on how much
could fit on either side. [#312](https://github.com/DenisSergeevitch/whales2human/pull/312)
examined pauses and [#742](https://github.com/DenisSergeevitch/whales2human/pull/742)
bounded the number of starts from binary flags. This question is
about an allocation of time, conditional on the two annotations
agreeing. It does not establish spacing or a receiver's behaviour.

## Already scored

Use the original [S101B](../SOURCES.md#s101b-buzz-tables) Data Sheet 1
ZIP, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`,
and [S148M](../SOURCES.md#s148m-norwegian-minute-records) minute data,
SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
All 28 deployment IDs overlap. These releases reuse Norwegian recordings
and may share annotation decisions. No independent acoustic validation.
Read S101B's named buzz starts and durations in milliseconds relative
to recording zero. Join to the same tag's elapsed minute starts in
S148M. As in [T-216](../theories/failed/regular-time.md), treat the
two activity columns as seconds out of 60, despite the field names.

Among 2,535 minutes with nBUZZ = 1 and both activity totals positive,
514 had a crossing interval and 279 lacked exactly one overlapping
interval. Keep one wholly contained buzz, absolute duration mismatch
≤1 s and combined activity ≤61 s. Let L and R be the free seconds
before and after it, and C the reported regular-click seconds. If
the activities occupy disjoint portions of the minute, then
C − max(L,R) is a lower bound on the time on **each** side.
The screen found C − max(L,R) >1 s in 933 of 1,742 minutes (53.56%)
and >2 s in 864 (49.60%). Giving tags equal weight yielded 50.47%
and 45.81%. The screen required 50% pooled at 1 s and 40% in the
checks. A second implementation initially counted 936 and 865 from
floating residues at equality. Rounding minute durations to nanoseconds
reproduced 933 and 864. We keep strict comparisons throughout.

## Challenges before scores

A minute with too much combined time cannot support the argument.
A match in one minute can also be accidental. For each retained
minute reconstruct **all** S101B onset counts and occupied seconds
from the union of annotated intervals in that minute and the five
minutes on each side. Require eleven consecutive S148M bins on the
same tag, all three measures finite and nonnegative, exact agreement
of each onset count and ≤0.25 s discrepancy in each occupied duration.
Use half-open bins. Require no combined S148M total above 60 s after
nanosecond rounding and C ≤ L+R for the tested minute. No filling
in missing rows. Do not select by experimental session.

On this strict subset predict that >1 s is forced on each side in
at least half the minutes both pooled and with equal tag weights,
and that the pooled share stays at least half after dropping each
recording year separately. Require ≥100 minutes on ≥10 tags across
≥3 years, otherwise leave open. Report all attrition. If any gate
fails with adequate coverage, retire the stable-majority prediction.
A separate diagnostic reserves 1 s for overcount of regular activity
and 1 s for extra room on either side. Report C − max(L,R) >2 s,
with a 40% pooled floor. A miss also retires the prediction. Test
the same eleven-bin checks with ±60 s misalignment of S101B, counting
surviving original test windows. These are alignment diagnostics.
Do not use them to change the primary rule. Independently recheck
eligible minutes and both bounds. Keep the original screen regardless
of outcome. The strict rule cannot demonstrate an immediate transition,
an uninterrupted train, actual click counts or social coordination.
