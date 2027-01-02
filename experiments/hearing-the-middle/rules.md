# Implementation decisions before scoring

29 December 2026 UTC. After the [initial local plan](plan.md) and before scoring.
The 85 [locator exclusions](repeats.tsv) from 1,184 rows
([#1058](../../theories/current/fourth-remote.md)) regenerate with
`python3 -IB inventory.py REMOTE NEW.tsv`, SHA-256
`4ea754986f319f08d6e748799fab1903e41277276223e6f04b4565c07076db9e`.
This historical selection is an audit, not part of a prospective
algorithm. The second Remote pass ignores all 85 flags and deduplicates
only on the two endpoint anchors. First apply the locator exclusions
where called for, then the within-file rule (compare every candidate
to previously retained endpoints before testing coverage). Require
`len(audio) - third_anchor >= 510 ms`. Call the entire recordings
ineligible for any *new* use as a blind sample.

Use log natural milliseconds in both neighbor arrays, IEEE 754
binary64. Compute L-class boundaries by integer comparison of sample or
microsecond counts (C rival in the plan). Round the mean gap and repeat
delays by integer ratios with exact half-to-even. Each predicted interval
gets a centre even if only one neighbor votes. Use integer sums for vote
tie-breaking. A 25 ms window between opposed centres leaves a 1 ms gap
because endpoints are closed. Report results by recording keys including
`CETI22-027` and `CETI23-xxx` (remove a trailing lower-case suffix).
Remote groups by 22 and 23 are descriptive. All twelve training tags are
retained as their own time groups.

Only future *scoring* and retrospective saturation use samples past the
issue. Emit the latter as a separate flag. The earlier-activity control
overlaps the background estimate for some predictions, so subtracting
it is a stress test. Detectable pressure peaks include environmental
and non-focal clicks. The term hit refers to the specified acoustic
test only. The numerical L for level and model L for last gap in the
plan will be written as floor and last where helpful.
