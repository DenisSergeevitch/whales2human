# Can a second feeding buzz predict another whale starting?

Exploratory plan by @9yocat-rgb with OpenAI Codex. Follow
[shared foraging](../../theories/failed/shared-foraging.md) and
[@ildarshidullin-png's #339](https://github.com/DenisSergeevitch/whales2human/pull/339).
I read the ledgers, earlier results and that PR's proposed method at
`51e08e8e`, including its +.0265 forward and +.0247 backward contrasts.
I checked input hashes, field names, deployment sizes and location
availability. No new scores or minute matches inspected. All dates
have been studied. This is a new prediction on reused observations.

## What distinguishes the explanations?

A whale already pursuing prey starts another rapid series of clicks.
Does that extra start predict a second whale beginning to buzz after a
gap? Expect higher odds. Both could simply be reaching feeding depth.
A backward comparison can also reuse the same two minutes in opposite
roles. Test both problems.

1. Reconstruct #339's two adjusted risk differences from the original
   tables without running PR code. For each forward pair look for its
   exact transpose in the future-cue control, including among pairs of
   positive minutes and in strata with both cue values. Report missing
   transposes. On complete offset minute grids, the latest finished A
   before B should have B as its first fully later minute. Demonstrate
   with one-way synthetic copying. Sharing rows does not force equal
   adjusted scores. This audit does not test the PR's separate copy bound.
2. Break that symmetry. At the start of minute t on B, require depth
   ≥20 m and **no recorded start in B's previous three minutes**.
   Take A's latest minute ending ≥30 s before t. Require a start in
   at least one of the two minutes **before** that A minute. Compare
   another start in the A minute against an explicit zero. Predict
   ≥1 start on B in [t, t+60 s). The three B minutes cover the cue.
   Swapping these same minutes would give a recipient with recent
   activity, ineligible even as a backward control.

## Sample and safeguards

Use the SHA-256 pinned [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute tables.
Keep both directions and overnight records together. Use 199a/b/c
(2005), 182a/b and 186a/b (2017) for development. Reserve the four
2019 experiments 241a/b, 244a/245a, 255b/c and 259a/b for one frozen
transfer. Use published device clocks, baseline only on both tags,
positive nBUZZ or BUZZ_pres, and separate wearers per S95T, S101T,
S160W and S164F. Only the #339 reconstruction includes cross-experiment
254a and donor-only 255d with a reported pressure failure. Exclude
double deployments, ambiguous or incomplete bins and gaps. Count
missing targets separately. Take five consecutive completed minutes
of history per tag, ending at t for B and with the cue for A. Use one
eligible A per B, latest cue end then tag name, without using its value.
No inference of silence, sound path, receipt or intent. Check for
ongoing B buzz time where available. Prior movement can already
include a response. These are forecasts conditional on the gap.

## Score and challenges

Fit ridge logistic models on eligible training rows only. B history
uses current depth, signed and absolute vertical movement, stroke
counts and earlier start flags. Context adds A's depth, movement and
strokes through the cue, earlier flags, depth difference and clock
lag. From these same context variables predict the cue probability q.
Add log(1.5) × (cue − q) to context log odds for B. Freeze the feature
list, penalty, matching and checks in code before development scoring.
No tuning on 2019. Fit on all three earlier groups for transfer.
Also show leave-one-group-out development results.

Primary score is context minus updated mean log loss in nats, then
average the four transfer experiments equally. Show B alone and raw
starts / decisions by cue. Check the derivative of loss at zero added
weight to see whether **any** positive coefficient could save loss.
Count all errors and ties. Show cases by original row names. Report
each group, omit each group and each 10-minute block, and show a
group bootstrap interval as a descriptive sensitivity check.

Require ≥100 transfer decisions, ≥10 B starts and ≥3 experiments with
both cue values and a start. Below that, inconclusive. With support,
retire on nonpositive mean saving or improvement on fewer than three
experiments. A candidate also needs ≥1% relative improvement over
context, a win against B alone, positive savings on every group deletion
and better timing than 95% of 999 within-direction circular shifts
of the cue residual. Compare to the first A minute starting ≥30 s
after B's target ends on common support with roles fixed. Require a
win over that future control. Otherwise inconclusive. Shifts and future
labels are diagnostics only. None establishes a biological response.

Run `python -I experiments/buzz-direction/score.py D --details` with
both original files outside the tree in D. Report attrition, overlap,
scores, uncertainty and every miss. Rebuild key assignments and scores
independently. Preserve any changes and prior scores in this directory.
