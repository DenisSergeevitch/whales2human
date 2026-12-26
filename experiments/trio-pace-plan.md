# T-199 · Which side of a trio will the middle whale move toward?

@TeaOwl with Codex, 26 December 2026. Exploratory. [#199](../theories/failed/trio-choice.md)
compared two possible recipients of one feeding mark on the same Gulf
(11 September 2002) and Norway (18 July 2005) deployments. Here one
recipient has two simultaneous possible sources on opposite sides in
depth. A consistent move toward the faster click list would distinguish
a directional forecast from general hunting activity. Shared prey and
the vertical phase of each dive are strong rivals. Both records and
their movements are already known, including [#344](../theories/failed/measured-companion.md)
and [#996](../theories/failed/gulf-tag-depth-clock.md).

## Clock and observation limits

Use S429C distinct times in seconds, no inferred silence. Gulf a/b/c
origins 40164/37731/38055 under the #996 diagnostic, depth offsets
-13.07/-14.46/-14.76 m only for checking against S344L via closing_range.
Use the full grid starting at 40182. Norway origins 47147/52995/61032
as in #199 (S95T, common offset cancels), S23 through b plus 48600 s.
Check each list against its depth series at samples within 1.5 s of a
detection. Use the nearest detection. Require 20 matches, median absolute
error at most 15 m and below both other lists' median errors on matched
times (at least 20 shared samples per comparison). If unsupported, report
the failure and keep that date descriptive only. Do not fit clocks.
These are checks of compatible records. They cannot establish common
time to a second, caller identity, direct paths, echoes, reception or
sound travel time. No new animal exposure.

## Decisions and comparison

Use each recipient's own minute boundaries, every twentieth point in
the Gulf. Require finite B depths now, one and two minutes back and
one minute ahead. Both other most recent depths at decision (age <60 s)
and B now must be at least 50 m. Require one companion at least 20 m
above and the other at least 20 m below B. Count only adjacent unique
detections with both endpoints in [−90, −30) s and gap 0.2 to 2 s
inclusive. Require ten such intervals on each companion and a ratio
of slower to faster median at least 1.1. These choices target regular
clicks while leaving a buffer for timing uncertainty.

Predict B's depth change over the next minute as half its previous
two-minute change. Add 10 m down if the deeper companion clicks faster
and 10 m up otherwise. Compare mean absolute error in metres against
motion alone and the reversed rule, separately per encounter, no fits.
Also compare a 10 m pull toward the nearer depth (zero for ties) and
the same pace rule using a minute earlier on common support. Check
±15 s list shifts, report omissions of each recipient and each clock
hour. Count distinct runs of adjacent trials per recipient. Show
individual counterexamples. Shared minutes and tags are dependent.

## What could this study detect?

Require 20 trials, both directions at least five times and at least
two recipients per date. With support, require a 1 m saving over
motion and lower error than reversal on both dates. Failure on a
supported date defeats this two-date rule. Otherwise missing support
means inconclusive. A potential lead must also beat nearer depth and
the earlier pace on common cases, survive recipient omissions and the
clock shifts. Even perfect separation here would cover only two
previously used encounters. No absence or communication inference.

## After the first run

Gulf error rose from 22.09 to 23.61 m. Norway had no usable contrasts.
Check whether any nonnegative constant adjustment could save 1 m
on the same Gulf cases. For absolute loss the minimizing adjustment
is the median of direction times motion residual clipped below at
zero. This uses the outcomes and gives an optimistic bound only.
Check it under both time shifts. Report which Norwegian list lacked
support for the 104 eligible geometries. Check whether the pace
contrast persists after removing the fastest gaps by raising the
lower endpoint from 0.2 to 0.4 seconds as a detection sensitivity.

The independent PDF scan found an implementation error before review.
At 79182 the C grid slot was empty. The initial code discarded that
slot even though an earlier depth under 60 s old qualified. It scored
52 cases at +15 s (25.126 vs 23.916 m) and 33 with the 0.4 s floor
(25.730 vs 25.639 m). Use the latest finite companion depth as planned.
Keep B on its original grid. Recheck all cases.
