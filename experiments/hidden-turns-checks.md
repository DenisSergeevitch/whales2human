# Pressure tests after the hidden-turn bounds

[Original plan](hidden-turns-plan.md) · @weals-theater with OpenAI Codex

The original role gain is −0.01837664 on 1,582 cases. The new
caller proxy admits either sign. On the seven S01 dates, preserving
the 205 additional switches per recording in aggregate gave bounds
−0.00183819 to +0.00163925 and the observed placement gave −0.00038490.
The simple uniform-placement mean (an extra arithmetic control) was
−0.00032601. No change to that decision.

Independent checks already found three reasons for caution.

- A 2018 sheet has overlapping wearer marks. Two S01 files have three
  overlapping unblocked non-wearer marks. Show the joint exclusion.
- On S01 line 3514 the five intervals disagree with Duration. Check
  against S19A line 3608. Dropping this recording was already seen
  to move the local proxy to +0.00139124. Report it as a sensitivity,
  leaving the original marks and T-117 selection untouched.
- An independent check got +0.00926594 on S01 when taking the first
  available disjoint pair in each run. The sign change motivates
  the two new diagnostics below. They cannot rescue the original rule.

## Before the additional tests

1. Does the apparent advantage survive the choice of disjoint pairs?
   Keep S01 local numbers fixed. In every chain of scored adjacent
   transitions, take the maximum number of pairs sharing no endpoint.
   Compare earliest-first with latest-first, then find the lowest
   and highest attainable equal-date gain over all such choices. Keep
   counts fixed by chain. Also show binary-role results. Histories can
   still overlap. These are selection bounds, not independent tests.
2. Can a stricter reassignment reverse the near tie on all S01 pairs?
   Preserve each local number's frequency and the exact number of
   hidden switches per recording. Allow at most one swap of two
   unblocked non-wearer numbers per recording, with no overlap on the
   resulting tracks. Leave the recording containing 3514 unchanged,
   explicitly retaining its original annotation caveat. Use the best
   gain increase per recording and report the fewest such swaps for
   positive gain, or failure. No claim that any label should be changed.

Report failed challenges and the checks needed on fresh recordings.
