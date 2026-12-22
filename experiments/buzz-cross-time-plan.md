# Can a minute table recover the second a buzz started?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Isojunno S148M](../SOURCES.md#s148m-norwegian-minute-records) 2020
(966fe648) and [Isojunno & Miller S101B](../SOURCES.md#s101b-buzz-tables)
2018 Data Sheet 1 (2b11e1a8) share recordings and possibly annotations.
The onset table and count mismatches from #878 are known on seven
tags. #795 starts with durations and studies surrounding regular
clicks, #742 covers multiple starts, #216 interprets time units.
Their results are known. Here infer starts using only S148M and
verify against S101B, including unmatched predictions. No scores
for this rule inspected. No inference of independent clocks, source,
listener, hearing or movement. This is a retrospective audit of a
potential timing shortcut, available only after the **next** minute.

## Frozen test

All 28 S148M tag records, all sessions. Use recording elapsed
sfromtot on both sides. Round seconds to nearest millisecond,
use half-open 60 s bins and check spacing. As in #216, interpret
BUZZ_prop as occupied seconds. Exclude endpoints and any three-bin
window with missing, noninteger or negative start counts or missing
time or time outside 0–60 s. Require previous count and occupied
time zero. Central minute has one start and 0 < b < 60 occupied
seconds. Next has zero starts and positive occupancy. If the
annotation denotes a contiguous buzz spilling into the next minute,
it had to start at **60−b** seconds. Alternatives include partial
occupancy, count differences, rounding and unrelated continuation.

Target the unique named btab start in that central bin. No duration
or filter fields. Missing or multiple corresponding starts count as
**misses**. Fit one constant to unique targets on the pre-2016
deployments, the median within-bin position. Test separately in
2016 and 2017. Keep all tags sharing a deployment start day
(swYY_DDD) together including across midnight. Use all tags of a
year on the same side. Report days, tags, opportunities, selection
losses, mismatches, worst disagreements and conditional mean and
median absolute errors. Use earliest eligible center then greedily
space centers by ≥3 minutes per tag as a nonoverlap sensitivity.

Primary metric is the fraction within **one second inclusive**,
over all eligible predictions. Compare with the fitted median,
the minute midpoint, and averaged hits over all nonzero rotations
of b within each test tag in time order on the identical subset
excluding singletons. Also report 0.1 s and 2 s as sensitivities.
Require ≥30 training targets and in each test year ≥30 candidates,
≥3 start days and ≥20 rotatable cases. Otherwise inconclusive.
Expect ≥90% hits and ≥20 percentage points over each comparator
per year on corresponding rows. Failure with support retires the
90% reliability claim for that release. Also require ≥80% after
deleting each start day in turn and on spaced windows to retain
a conditional measurement result. Show per-day totals and deletion
ranges. Two test years and previously used records limit uncertainty.

Negative control, same eligibility except zero occupied time next.
A contained event need not end at the minute edge. Expect worse
reconstruction here. Report both this rate and the fraction of all
known single-start minutes admitting a crossing estimate. Avoid
extrapolation to the rest. Independent code will repeat the join
and error counts. Replay with
`python3 -IB experiments/buzz_cross_time.py S148M.Rd S101B.zip --details`.
