# Does movement persist longer on a calling descent?

28 December 2026 · @ormeilu with Codex (design, code and independent check).
Exploratory audit on one reused development day. [Movement guide](../../theories/current/listener-summary.md).

Closest is [T-426](../../theories/current/stroke-pause.md) on the same
2 March 2015 Dominica encounter. On that tag 12 of 54 crossings were
late, but a delayed move into gliding predicts **longer** persistence
of motion after a coda than on B's preceding descents at the same
depth, vertical speed and effort, even when a single crossing is late.
Ordinary loss of effort with depth should recur there too. I know
[the one-cycle replay](../../theories/failed/stroke-replay.md),
[posture turnover](../stroke-turnover/README.md), open #4263 and the
[opposite transition](../../theories/failed/glide-return.md).
I inspected schemas and earlier reports, no new movement scores.
The question here is whether the leading day even supports that comparison.

## Records and timing

Use the single development group dm061 in [the register](../../tools/encounters.csv).
Hold all S01 sections, S06 061a/b/c, S07 crops and S19A reannotations
together. Only the following views enter. No partial dates, training
or reserved outcomes. Check full SHA-256 before use.

* [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., CETI and DSWP,
  [Zenodo](https://zenodo.org/records/10817697), CC BY 4.0,
  sperm-whale-dialogues.csv as dialogues.csv
  1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
  Every REC beginning sw061b, header line 1. A is any local Whale >1
  on B's tag. No identity across rows. Do not use IPI or infer
  hearing. Roles are retrospective and may reflect loudness, overlapping
  clicks, echoes or multiple whales. No independent direct path,
  transmission delay or clock drift bound. Test a tag timing association only.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., CC BY 4.0,
  v2 sw15_061bprh10.mat
  3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861.
  B is the putative wearer. Use raw A and M and p only, avoiding
  drifting posture. Zero-based 10 Hz samples [20,267380), after
  [false pressure](../../tools/s06.py) and before the earlier
  [posture cutoff](../behaviour-labels/deployments.csv) vs 26800 s.
  This supports attachment provisionally. Abort on nonfinite data
  or zero sensor length in the interval.

Use third click to avoid needing the end. Require ≥3 clicks with
positive first two gaps. At TsTo + ICI1 + ICI2 drop if another sw061b
row started in [TsTo−2 s, third click] (any role), so do not select
using later marks. Also omit lines 52 and 129 as disputed. Count starts
even on excluded rows. Use exact decimal seconds, no offset. Decision t
is first sample at or after third click. Perturb all call times ±0.5 s
separately as stress tests, not calibrated uncertainty. Do not use
the outcome for eligibility. Change later sensor samples from t onward
and delete starts after click three to check the decision.

## Previous descents

At i use samples strictly before i. Define a dive by a run of p≥5 m
starting after an observed p<5. Require last 16 s within that run,
last depth z≥20 m and both 8 s changes ending at i−1 and i−81
≥2.4 m (0.3 m/s, [T-426 direction](../../theories/current/stroke-pause.md)).
Use v = total change from i−161 to i−1 divided by 16 s.
Apply these tests and the effort test below also at floor(10 TsTo),
so B must already be on the way down and active. Use at least
161 samples of history and reserve 40 s of file at every decision.

Normalize each raw three-vector to unit length. In each of two
consecutive 80-sample blocks ending just before i remove a least
squares intercept and linear sample trend separately per axis.
Strength is square root of mean summed squared residual across axes.
Require both accelerometer strengths ≥.020 (scale motivated by
[#3702](../glide-return/plan.md)), both magnetic strengths ≥.010,
and later/earlier between .5 and 2 inclusive for each sensor.
This tests sustained tag activity, not validated fluke beats.
For each sensor reference R is the mean of its two strengths.

Consider every integer second in earlier dives of B meeting the same
state test at that second, 40 s follow-up completed before t and
no listed start in the last 10 s including both boundaries. This does
not certify silence. Match |Δz|≤10 m, |Δv|≤.25 m/s, each R ratio
within [2/3,1.5]. Report support before effort matching too (depth
and speed rules alone, retain previous dive, coverage and start veto).
Minimize sum of squared differences scaled by those limits (log ratios
divided by log 1.5), tie earlier. Permit reuse. To test shared calling
context separately require the same count category 0,1,≥2 starts
in [−30,−2) seconds relative to the decision on either side and rematch.
Use the first state-qualified cue per dive before matching. Report
support for every other qualified cue without scoring it.

## Measure and challenge

From each decision test starts 0,1,…,24 seconds ahead for two successive
8 s blocks both below half their own pre-decision R on **both** sensors.
Require p≥5 m throughout from decision through both blocks, and final
depth greater than decision's last prior depth. Y is earliest qualifying
start in seconds, 25 if none (restricted waiting score, including turns,
never claim confirmed persistence from a cap). Flag caps and later
listed starts in [t,t+40 s) separately. As a placebo move both decisions
back 40 s on the same records, recompute references and Y, requiring
the same active descending state at both earlier times. Do not rematch.
Use Y of the previous dive as baseline. Predict min(25,baseline+5)
after the cue (one nominal cycle). Report paired differences and absolute
error saving equally over dives, range deleting one dive, also removing
pairs capped on either side. Require ≥3 distinct matched cue dives,
positive saving and mean difference ≥5 s under both clocks and nominal,
also on context matches and greater than placebo difference (≥3
placebos). Missing support is inconclusive. Otherwise failure of any
direction or magnitude gate retires this prediction here.

One date gives best one-sided sign probability 1/2 even if every
comparison agrees. Removing it leaves nothing. No power to exclude
a 5 s effect or pass a Listener check. Independently recount eligibility
and matches from the pinned files, plus waits if supported. Check a
synthetic continuing five-second oscillation vs one that stops.
Run python3 -I experiments/descent-coast/score.py D and check.py D
with both pinned files in D. No source samples for distribution.

28 December, implementation note before scoring. A run may intersect the
left edge only after a below-5 sample. Its last 160 samples must include
i−160 through i−1, with i−161 available for the speed. For depth/speed
support ignore the earlier control's effort screen and R ratios only.
Resolve ties for first eligible decision by CSV line. Shift starts and
decision clocks together. Use nominal only for the context and placebo
gates (compare ordinary and placebo gaps in the paired subset). A shifted
placebo point lacking history is unavailable. Future-start flags use
each window's sample clock, so a call whose third click triggered the
decision does not count as a future start. Data-integrity and attachment
checks are retrospective. Prefix challenge checks the state and start
screen, with pre-screened file extent fixed. Synthetic motion uses
(.08 sin(2πj/50),0,1) normalized for both sensors and +1 m/s from 100 m.
