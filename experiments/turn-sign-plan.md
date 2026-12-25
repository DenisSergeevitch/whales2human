# When should a forecast borrow the other whale's turn?

@weals-theater with OpenAI Codex · 2026-12-20 · exploratory.
We know the small paired sample of [T-49](../theories/current/convergence.md),
the vertical-pace result [#227](https://github.com/DenisSergeevitch/whales2human/pull/227)
and earlier work on turning (#39, #79, #90, #103 and #212).
This test concerns the **signed horizontal change** on B and the
earlier signed change on A. Freeze this plan before scoring. No
new dates, no training or selection on reserved encounters.

## Sample and timing

Use S01, S06 and S19A with the exact input hashes, duplicate screen,
time bins, coverage, first-five-click matching and six-second spacing
of T-49. Use the 53 spaced pairs of #227 with exactly one local
role 1 (A), the other role on B, both focal flags agreeing. Exclude
pairs touching S01 lines 2100 or 2152 after selection, without
replacement, following the pulse concern in
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
Count each linked event once. A is a provisional source. B is a
possible recipient. This retrospective pairing uses later annotations
and coverage. No proof of direct propagation, identity or hearing.

On B's local clock at first click +2 s, mark C if the last two
of the four opening intervals sum to less than the first two.
Ties are off. Only B's received gaps drive this decision.
For each tag read S06 head in radians at 10 Hz. Use the circular
mean over ten samples ending at floor(10 times local onset in
seconds) plus the specified offset in ticks, zero based.
Wrap all endpoint changes to [−180,180) degrees.

- U is A's change from −6 to −1 s relative to its own first arrival.
- V is B's change from −3 to +2 s. Y is B's change from +2 to +7 s.
- Abstain if a predictor window has nonfinite values, circular
  resultant below .90 or any absolute pitch at least 60 degrees.
  Count unavailable future headings separately. A weak resultant
  or steep pitch at follow-up is a sensitivity flag only.

## Test and rivals

Forecast Y by V when C is off and .75 V + .25 U otherwise. This
mixes signed turns arithmetically. A positive sign denotes the positive
sensor convention. This does not estimate a bearing to A. Compare
absolute wrapped error to repeating V, holding heading (zero),
always using .25 or .125 of U with the remaining weight on V, and
two cue controls using .75 V alone or .75 V − .25 U when C is on.
Damping a noisy earlier turn could explain an apparent benefit.

Average events within date then dates equally. To support the rule
require ≥0.5 degree gain over repeat and positive gain over each
other fixed comparator, improvement over repeat on all three dates,
and a one-sided fraction ≤.05 matching or exceeding the gain over
repeat under all cyclic shifts of C within ordered tag pair and
date, including ties and identity. Retire this rule for nonpositive
gain against repeat, hold or cue-only damping. Otherwise call it
inconclusive. Fewer than 20 forecasts, three dates or two dates
with both cue states means insufficient support for a positive result.

Show all errors, omissions, individual reversals, equal-date gains
dropping each date and removing each event. Replay without other
marked activity during the opening, on opposite initial signs U,V,
without weak follow-up, and with contested rows restored. Test
agreement across tag views, a shortest-arc interpolation for the
±180 degree seam and a negative control with both motion windows
10 s earlier but the same C. Use matched cases for this time check.
These controls cannot recover continuous observation, remove shared
activity or establish causation.

## Could any fixed weight save it?

As a diagnostic, minimize the observed equal-date error over every
single weight w from zero to one, for the conditional blend, constant
blend, and conditional and constant damping. Check endpoints and
all residual multiples of 180 degrees, where the piecewise linear
loss can change slope. Report these in-sample bounds separately.
They cannot rescue the original forecast. Check raw rows and scores
with independent code. Replay from the root with
`python3 -I experiments/turn_sign.py "$D" --details`.
