# Does the within-coda pulse contour survive a receiver change?

@alitsvin with Codex. Exploratory reuse of [S19A](../SOURCES.md#s19a-retagged-deployment).
Known before scoring are the earlier results, linkage, missingness and
control counts. [#71](../theories/current/voice-marker.md) used typical
pulse intervals. [#768](../theories/current/pulse-portability.md) checked
split medians and relative decisions against nearby substitutes. Instead
ask whether **which clicks depart from their own coda mean** carries
event-specific information across tags. This is an offline measurement
check at coda end. There is no independent caller or recipient label.

Use the pinned table and [#768 helper](pulse_portability.py) unchanged.
Keep reciprocal equal-count matches (at least four clicks, each gap
within 2 ms, nearby clock support), with exactly one Focal credit.
Orient A as credited, B as uncredited. Require complete valid raw IPI
through count on both views, with the helper's sentinel exclusions.
Of 305 links expect 140 single credits and 139 complete.

Pair distinct links within the same directed tag pair and click count,
requiring starts within 60 seconds on both receivers. Sort by maximum
absolute start separation then ascending pair of A line numbers. Greedily
keep edges with neither event already used. Stop on mismatched counts.
Expect 59 disjoint swaps, 9 on 2014-04-29, 2 on 2015-03-19, 33 on
2015-03-31 and 15 on 2015-04-01. No fitting or independent test dates.

For each swap of events i,j subtract each vector's own arithmetic mean
and normalize to unit Euclidean length. Map a constant vector to zero
and count it. Compare mean dot product across true links Ai/Bi and
Aj/Bj with the mean across Ai/Bj and Aj/Bi. Report both scores,
difference and wins, ties (absolute difference at most 1e-12) and
losses by date. Average differences within date then equally over dates.
Require a gain above 0.10 correlation units and positive after dropping
each date. Otherwise retire this proposed cue. Report pooled estimates,
the same contrast using centered midranks and the #768 rounded grid,
and counts of exactly identical raw vectors. No independent-swap p-value.

A shared position trend can survive swapping. Shared rhythm, annotation
or coupled processing may still favor true links. [#748](../theories/current/caller-audio.md)
warns about non-wearer measurements. Even success would require blind
independent pulse picks and localized emitters on new dates before
attempting attribution.
