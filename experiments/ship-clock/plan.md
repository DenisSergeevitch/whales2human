# Does spreading calibration across time help predict the last sonar session?

T-2648 follow-up - @ivanbaluta - 28 December 2026.
Exploratory. Fixed before scoring the new rules.

[T-2648](../click-imprint/pings.md) used the tenth of signals
with the smallest combined delays in each session. Its first and
third anchors missed the middle median by 41 ms. Its first two
[missed the last median](../click-imprint/pings.txt) by 186 ms.
The correction changed sign in rate when all pairs were used.
We know those checks, the counts and the earlier deletion results.
The original selection followed inspection of this same encounter.

If a few short periods dominate that fit, forcing the early
arrivals to span each training session should improve predictions
on **individual** pairs in session three. If signal type, path
changes or the way starts were marked dominate, the extra time
coverage need not help. Score every matched last-session pair,
without ranking it by its observed delay. We are checking transfer
between sessions, not extrapolating to other encounters.

## Inputs

Use the [T-2648 extract](../click-imprint/transmission_slots.csv)
at 75a62ea6e from [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Verify SHA-256
`f07091cb027cd3d114674fb862f94c8215ad8f5728871b9dbfb7e0d25f28816f`
after converting CRLF to LF. [Reconstruction](../click-imprint/review.md)
by @gulldan from [Burslem, Miller and Isojunno](https://doi.org/10.17605/osf.io/g698z),
experiment_clean.RData v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the 3S-2019-OPS field, sonar, tracking and annotation teams.
No new raw data. This tests the extract as released. No check
of the full archive's completeness.

One spent encounter off Norway, 29-30 August 2019, sw19_241a (A)
and sw19_241b (B). Hold all overlapping views together. Do not use
S429C detections, whale names, the minute baseline or heading
fields. See the [known faults](../../tools/known-faults.md).
Different signal types occur in different sessions, so a time
effect cannot be isolated from signal type.

## Rebuild the pairs

1. Use decimal values as written. Read sessions 1, 2, 3 (HPC,
   HPD, HP6), each with slots 1 through 121 in order. Use t_s
   (GMTtime minus 1567067566.040627) as schedule time t in
   seconds, range_a_m and range_b_m as estimated paths in metres.
   Split son_a_s and son_b_s separately on vertical bars, ignoring
   blanks. Their row placements are storage buckets, not matches.
2. Add 4230 s to B starts only. For each tag match a start s to
   a slot when |s - t - range/1500| <= 7 s and each is the
   other's only candidate across the schedule. Reuse the
   [parent rule](../click-imprint/pings-plan.md). Require A 292
   of 297 starts and B 291 of 295. Keep slots paired on both
   tags. Expect 101, 86 and 80. Check that removing the last
   session and its start buckets leaves the first two pairings
   identical. Stop on an input or pairing discrepancy.
3. Define eA and eB as s - t - range/c on their respective tags
   after the adjustment, with c = 1500 m/s. The target z = eA - eB
   is the residual correction to B in seconds. Rank by eA + eB
   ascending, breaking ties by lower slot number. Use the middle
   value for medians and average the two middle values for even n.

## Two early sessions, one later test

Divide each 121-slot session into 11 consecutive groups of 11
scheduled slots, without closing holes. At least six groups with
pairs per session are required, including after omissions. Otherwise
report insufficient coverage. The groups are time segments within a
session, not independent trials.

- **Spread line.** In each of HPC and HPD select the lowest-ranked
  pair per nonempty group (smallest sum). Take the median t and
  median z separately over those representatives, one vote per
  group. Use the straight line in t through those two anchors.
- **Pooled line.** Repeat with the smallest 10% of sums across
  each whole calibration session, rounding the count up, exactly
  as in T-2648. Compare to the spread line on the same test pairs.
- **Hold HPD.** For each of the two selections keep its HPD median
  z fixed. Also report holding the median over every HPD pair and
  using zero correction. A constant can work better if there
  is no stable rate to extrapolate.

Freeze all predictions after the second session. Use t for each HP6
slot. No last-session SON mark enters any fit. Once the last session
has been matched, report errors for all 80 pairs. No forecast of
detection. Give each pair equal weight. Report median absolute error,
90th percentile (sorted rank ceil(0.9 n), one based), maximum with
earliest slot on ties and count within 100 ms inclusive. Give the
spread line's wins, losses and exact ties against the pooled line
and its own hold, the first win and loss by slot, and results by
test group. A win means smaller absolute error.

## Test and challenges

Require the spread line to cut median absolute error by at least
100 ms against **both** the pooled line and the spread HPD hold.
The scale comes from the parent middle-session criterion. Require
a strict lead over both after deleting each nonempty group once
from any one session. Refit both methods on the retained pairs
with original group boundaries. Recompute the pooled count.
Report the range and worst omission for each contrast. A miss
retires this improvement on this record. Separately, call it
accurate to 100 ms for a majority only with at least 41/80 hits.

Repeat the full comparison without omissions using 1450 and
1550 m/s, keeping matches fixed and recomputing residuals and
selections. These sensitivities cannot rescue a miss. For the
primary speed also report where the pooled selections fell and
what each fit predicts at the last session's median matched time.
Check sign, slot grouping, missing starts, ties and the training
cutoff with tests. Verify the matched counts and scores separately.

A small error would mean agreement with these annotations. The
schedule, estimated paths and first arrivals lack independent
checks. A long gap between the final two sessions amplifies
calibration errors. No independent hardware clock, tag motion
timing, caller assignment, hearing or listener behavior is tested.

Python 3.12, standard library. From the repository root run
`python -I experiments/ship-clock/test_method.py` then
`python -I experiments/ship-clock/run.py`.
