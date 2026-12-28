# Could a misplaced zero account for the one paired bank?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement audit.
The [movement guide](../../theories/current/listener-summary.md) and
[listener map](../../theories/current/listener-map.md) concern forecasts.
Here both outcomes, earlier movement (>5° net in both) and the two tags'
surface warnings in [T-1632](../behaviour-labels/README.md) are known.
I have read the archived context rows, not examined the sensor traces.

Closest is [T-525](../../theories/current/side-roll.md) by @Oyshoboy:
on its same two uniquely corroborated openings (119a, 078a), a *constant*
roll zero inferred before the opening that preserves initial eligibility
but removes the only held bank would distinguish an offset-sensitive label
from one requiring a change even after that allowance.

[T-2669](../posture-audit/decisions.csv) command 0546 gives 7 rather than
8 development banks under the whole-frame sensitivity, on 71 rather than
74 decisions. Neither of these two measured tags is on its change list.
[T-1613](../../discoveries/compass-repair.md) concerns 119**b**, not 119a.
[#4263](https://github.com/DenisSergeevitch/whales2human/pull/4263)
updates stroke and turn summaries. [T-904](../../theories/current/frame-qc.md)
cannot detect a mount that moved while the conversion stayed fixed.
[T-2647](../../discoveries/drifting-posture.md) found fixed conversions
on these tags and did not validate a roll repair. We test roll about the
published long axis only. Real posture at the surface, acceleration,
a wrong nose or movement of the tag during a turn can mimic an offset.

## Two reused groups, no fitting across dates

| Date | S06 file | Analysis interval in file seconds, end excluded | SP1 lines on B and paired view | Baseline |
|---|---|---|---|---|
| 2014-04-29 | sw14_119aprh10.mat | [697,33363) | 3537 / 3631 | bank |
| 2015-03-19 | sw15_078aprh10.mat | [2,35538) | 1335 / 1476 | no bank |

These are all two complementary cases in T-525. Exclude its other 72
development and both later forecasts. Bind all tags, excerpts, S01 and
SP1/S19A reannotations that day together. No new or partial dates.
Both have a shorter second gap (T-525's odds increase), so no between-cue
estimate or power to infer absence. A is the annotated nonwearer, B the
recorder's presumed wearer. Import these retrospective assignments and
the opening screen from T-525, not the pairing as independent proof.
No attempt to time emissions or to infer a direct arrival, identity or
hearing. Missing calls, shared clicks, echoes, retrospective labels,
inter-tag drift and unknown filter delay remain. Check the two possible
decision ticks on B's file clock, no propagation or clock offset applied.

Use [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY
4.0, SHA-256 from [inputs](../inputs.sha256), fs exactly 10 Hz. Use
[T-1632 boundaries](../behaviour-labels/deployments.csv), also skip
first 2 s on 078a for [pressure startup](../../tools/known-faults.md).
No listed internal skip, later pressure fault, unstable compass or sign
repair here. Truncation and the original frame are retrospective.
No new annotation download. Use only depth_m and vertical_ms from
[T-686](../galapagos-ocean/extensions/dominica/retag_context.csv)
(SHA-256 dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda),
derived from [SP1](../../SOURCES.md#sp1-retagged-openings), DSWP,
Assayag et al. aab40e2, and S06. Ignore all old angle columns.

Reconstruct the archived locators by [their definition](../galapagos-ocean/extensions/dominica.py).
Find the unique zero-based tick f = floor(10 × TsTo) matching both
medians: median p[f−4..f] and (median p[f−14..f−10] minus median
p[f−64..f−60])/5, within 0.000005 each. Search only with all 65 ticks
inside the interval. Abstain on ambiguity. This is retrospective record
linkage. The ceil in [T-525](../three_click_pitch.py) permits q=f+10 if
exactly on grid and f+11 otherwise. Require agreement, show both.

## Before scoring

1. Reconstruct the fixed conversion by least squares A to Aw on the
   first 600 samples of the analysis interval. Require rank 3 and a
   positive determinant. Apply it to tag-frame A throughout. Use
   [T-1613 formulas](../compass-repair/repair.py), degrees, roll =
   atan2(right,up), pitch = asin(forward/norm) clipped to domain.
   Require finite inputs, nonzero norms, complete history and follow-up
   and agreement with released pitch and circular roll to 0.01° on
   each scored window, else flag and withhold the case.
2. Estimate a putative level from earlier shallow pauses. Take whole
   file seconds starting at interval start, ending by f/10 minus 30 s
   (keep controls separate). Use seconds with mean p <3 m and absolute
   difference between mean p on that and preceding second <0.15 m
   (adapted from [T-2647](../nose-axis/frame.py)), only with both
   seconds inside. Take coordinate medians of converted A over ten
   samples, then coordinate medians across the last up to 120 qualifying
   seconds. Use atan2(right,up) as offset. Require 12 seconds as in
   T-2647. Also show offsets separately on earlier and later halves
   (floor half earlier, ≥6 each), last age, and signed wrapped shift.
   Split disagreement in classification means uncertain. These are
   independent of the scored window, not of B's habits. No claim that
   B was upright. Abstain on missing support or undefined direction.
3. Subtract one offset from every roll, wrapping to [−180,180).
   Compare zero with estimated level and each half. Reapply T-525's
   rule: all q−20..q within ±20° roll and ±60° pitch to issue. Bank
   if any ten consecutive ticks in q+1..q+100 all have |pitch| ≤60°
   and all roll ≥35° or all ≤−35°. Separate nonissue from a miss.
   Also report signed wrapped roll change f−20 to f−1, and repeat
   at q−150 as a same-tag pre-call control regardless of other calls.
   This holds local activity approximately, not exactly, fixed.
4. Independently of surface assumptions, intersect every prior roll
   ±20° to get the full admissible zero interval for each original
   issue (these prior rolls are within ±20°). Over that interval test
   all breakpoints where a future roll minus zero reaches ±35° or
   wraps at 180° modulo 360, both endpoints and one midpoint per gap.
   Report possible labels and nearest distance from zero to a change
   of label (infimum), separately the distance to losing eligibility.
   A nonissue under zero has no such comparison. Check the interval
   and labels directly with released angles in an independent pass.
   As a positive control plant a +10° axial rotation in the converted
   vectors throughout including calibration pauses, and subtract its
   new estimated zero. Require unchanged centered classifications.

Primary prediction fails if no constant preserving issue erases 119a
on either clock. Support needs erasure by the pooled and both split
estimates on both clocks with 078a still issuing without a bank.
Otherwise unresolved. Report each date, no pooled significance. Without
119a no positive remains, without 078a no paired negative. No stage
change. Repeat with Python, NumPy and SciPy from repo root:
`python3 -I experiments/bank-zero/score.py S06` and
`python3 -I experiments/bank-zero/check.py S06` (directory of two MATs).
