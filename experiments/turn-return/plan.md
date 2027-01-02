# Can a turn toward the caller register as drift away?

28 December 2026 · @ivan-magda with OpenAI Codex · exploratory measurement audit

Closest is [T-3626](../../theories/current/steering-onset.md) on the same 356
T-2038 Northeast Channel bout–track pairs (195 with four later centres,
also overlapping [#2570](https://github.com/DenisSergeevitch/whales2human/pull/2570)):
a negative contribution to later drift from a brief approach followed by recovery,
but not from the same initial approach without recovery, would distinguish
return to the old path from simply resuming the old rate.

I know their published results including 75 early endings, the later score
−0.002 and simulations of sustained and minute-long changes. I inspected
schemas, example rows and code, not this contrast. See the
[guide](../../theories/current/slow-click-summary.md). Issue #1062 includes
male tag requests and caller records, no new linked recipient paths used here.
This tests what the measurement can distinguish, not absence of a response,
power or a new progress check. No training, holdout or reservation.

## Reconstruct the comparison

Use [T-3626's eight pinned files](../steering-onset/inputs.sha256), stop on
digest mismatch. University of New Hampshire and JASCO Applied Sciences,
[AEON 2025](https://doi.org/10.25921/3xxc-dy12), @yesetsissenov archive work,
@abarsegov summaries [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
and [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Terms unclear,
publish code and aggregates only. Group all views by UTC file start date,
including #1675, #1681, #1863 and #2022. All spent. Use every listed bout
on AMAR511 (2022-02-02 to 2023-01-03, sides tracks) and AMAR370
(2024-05-15 to 2024-12-11, last tracks), excluding AMAR700 and other sites.

Follow [original join](../steering-onset/plan.md) and [later fit](../steering-onset/after-plan.md).
Cross all listed slow bouts A and hunting drifts B within recording
(check unique recording per UTC minute of start). Keep absolute bearing
difference wrapped to [−180,180) from 15 through 165 degrees. Match each
retained drift once to tilt zero local whale index with same first and
last centre and nearest wrapped mean bearing within 0.06 degrees, stop on
ties or reuse across drifts. Use all listed centres in time order including
edge windows. Retain pairs with at least four centres strictly after A's
first marked click. Both sides use future data. Neither caller identity nor
hearing follows from direction, and a track may combine animals. Same
16 kHz array, zero clock offset and drift between tables, onset rounded to
0.01 s, no adjustment for travel, echoes, masking or processing delay.
Only recorder time is tested.

## Paired intervention

Orient angles toward A using the original bearing side. Add to B's existing
trajectory, separately for each pair, 0.5 degrees/min for one minute from
onset, then −0.5 for one minute, then zero rate (back on original line).
Compare with zero added rate after minute one (offset retained). Scale from
[T-3626](../steering-onset/cross-plan.md), one minute from the hunting
test and window width, symmetric recovery for zero final displacement.
Keep detection, assignment and earlier course fixed. For x minutes relative
to onset and h(x)=max(x,0), offsets are 0.5 times h(x)−2h(x−1)+h(x−2)
and h(x)−h(x−1) respectively. Fit ordinary least squares with intercept
on later centres. By linearity fit offsets alone for the exact change
in unstandardized slope, not a change in the clipped score.

Predict strictly negative change for more than half of eligible pairs with
recovery, none without. Zero counts against. Require majority in each
deployment and after deleting any one original week (Unix UTC day div 7)
or call it unstable. If pooled majority fails retire it. Report positive,
zero and negative, mean change, date totals and deletion range. Challenge
with whole tracks on the same pairs, earliest eligible bout per local track
(ties by file row), and averaging each offset uniformly over its 60 s
window instead of sampling its centre (same later centres). Also restrict
to tracks with two or more centres at or before onset and a centre at or
after two minutes to check prior and recovery coverage. These checks
describe dependence on sampling. No assumption of independent pairs.
Independently verify signs by pairwise differences. Run from root with
`python3 -I experiments/turn-return/audit.py`. Next test needs continuous
positions before and through recovery and independently timed arrivals.
