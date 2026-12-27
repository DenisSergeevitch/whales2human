# Could the unlisted May candidates fill these particular seconds?

25 December 2026 · after [the broader check](all.txt). Among 238 and 84
matched edges the H difference is +0.19657 and rows ending at or after
B start account for +0.17302. In all waits ≥4 s the H gap is +0.11527
before and +0.06081 after the 1 ms screen. A separate count found shared
marks in 149/671 early vs 0/94 May overlapping complete A/B pairs using
closed spans. We saw [#1647](../../theories/current/missing-codas.md)
and counts per file, not where its finds land relative to our windows.
This is a post-result measurement audit, on the same recordings.

Re-run the unchanged [#1647 finder](../missed-codas/find.py), forward
only, on the 19 launch recordings with strict pairs. Use the same S01,
S19A rhythm bank of 270, sound and workbooks pinned in its
[manifest](../missed-codas/inputs.sha256), frozen day weights, first
channel at 60 kHz, no time correction. Keep score ≥0 and unscreened,
sort by (t0,t1) within file. Require exactly one existing judge-two
answer per candidate. Accept y and p, as in #1647. Separately allow
**all** these candidates, even rejections. Never relabel an animal.

Treat every allowed candidate first peak as a potential A start on
that worksheet, even where the source is unknown. Use its recorded
first peak as returned by the finder, no adjustment. With B and matches
fixed count previously empty final seconds (t−1,t] it could fill, once
per wait and per focus edge. Also expand to [t−1.03,t+0.03] to stress
30 ms peak or onset uncertainty in either direction. Count only additions
to the original flags. Do not penalize other windows. This maximizes
H for those candidate lists. It is not a correction or a bound on all
unlisted calls. A missed B would change the waits themselves.

Report each day, each file with counts only, and the main weighted H
gap after these additions. Apply the same challenge to each single
return ≥4 s and compare with raw and screened early rates. Give the
minimum number of distinct May waits that would need a new flag to erase
the matched gap, allowing unrestricted additions to zeros in order of
largest total weight per wait, grouping repeated edges. If this list
could fill the gap, the explanation stays viable on timing alone. If
not, reject only sufficiency of this list with endpoints fixed. Verify
the membership count independently by direct scan vs interval lookup.
Do not publish candidate times or recordings.
