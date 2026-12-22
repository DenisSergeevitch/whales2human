# T01 | Does time since the last pursuit change the value of a partner's clicks?

@TeaOwl with Codex. Follow [#102](https://github.com/DenisSergeevitch/whales2human/pull/102)
on movement history. Test a new forecast on two 2017 pairs. Unlike
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101) on effort,
predict signed vertical velocity and compare short and long gaps within
recipients. Prior access: #101 results, earlier 2005 analyses, 2018
paper including speed summaries, data dictionary, CSV headers and part
of one 196a row, deployment metadata. No aligned 2017 velocities scored.
Exploratory. No fitting, no 2005 reuse, no tuning on either date.

Isojunno and Miller 2018 Data Sheet 1, btab CSV, all coarse-filtered
audited series. ZIP SHA-256
2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5.
Use Lam et al. 3S-2017 Table 3.7 attachment UTC plus sfromtot.
July 1 sw17_182a/b start 17:00:35 and 17:17:16, overlap through
06:00:52 next day. July 5 sw17_186a/b start 17:03:51 and 23:08:53,
through 11:46:32 next day. Keep each pair together through midnight.
Also check common baseline windows in Table 3.8 (17:36 to 22:18
and 23:40 to 04:12 next day, ending before the first trial).

At onset t of B's next annotated buzz forecast mean vspeed_mean
during that buzz (positive down). Require B's immediately previous
buzz to have ended in [t-600,t), and the latest other-tag A buzz
ending in [t-600,t-30] with its own immediately preceding buzz
ending 0 to 600 s before that A onset. All four bouts must lie in
the shared recording period. Require finite prior speeds, depths,
positive durations and A peak rates, observed target speed. No
inference from unmarked intervals. No target features beyond onset.

B alone predicts half its previous velocity. Direction is sign of
last A mean depth minus prior B mean depth. Shared forecast adds
0.10 m/s in this direction. Cue instead adds 0.20 if A peak rate
(rMax) rose from its previous buzz, zero if it fell, 0.10 on a tie.
This small fixed step tests attraction to a changing pursuit signal.
Reverse the update and rotate the rate-change sign by every offset
within recipient and gap class, retaining depths and outcomes.
Compare mean absolute errors. Rival explanations are persistence,
dive phase, prey, unequal detection and shared exposure.

Short gap = at most 120 s from previous B end, long = over 120 s.
These are proxies for repeated pursuit versus resumption. Expect
greater shared-minus-cue error saving in long gaps because B's own
movement history may be stale. Compare within recipient, average
recipients equally per date then dates equally. Require at least
five cases per class on every recipient for the interaction. Require
long gain >=0.01 m/s and long minus short gain >=0.01 on both days,
positive contrast in each recipient, long cue beats B alone, reverse
and mean rotation, contrast positive after omitting each donor buzz,
excluding B already moving toward A (prior velocity times direction
positive), and keeping baseline windows only. If covered and pooled
contrast or long gain <=0, reject this update. Otherwise unmet checks
or insufficient coverage are inconclusive. Report all cells even
where a contrast is undefined. Recount independently. Replay using
python -I experiments/pursuit_gap.py ZIP.

## Recording origin correction plan

Exploratory correction after reading [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
and before rescoring. Preserve the original scores and thresholds.
Apply its independently reported recording offsets relative to the
attachment table (-282, 0, 0, +5 seconds for 182a/b and 186a/b) to
S101B starts only. Keep the original conservative attachment overlap
and exposure windows. Check old selected cues for less than 30 s lead
and for endings after target onset. Rebuild all 2017 assignments, controls
and exclusions. Compare the same outcomes under the original criteria.
A common two-hour shift on the three 2005 records cancels when all times
including coverage bounds are expressed on the same relative scale.
No new encounters or acoustic validation.
