# Does a later coda shift a lull in turning later?

@Waland2 with OpenAI Codex · 21 December 2026 · [T01](../../theories/current/dive-intention.md)

[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
found less net rotation two to four seconds after incoming starts,
but also a dip before them. A shared quiet phase could explain both.
If a coda actually times a brief lull, **a one-second difference in
start time should predict which second is quieter**, even given the
wearer's recent turning and the fact that a coda began. Compare
starts inside a clock interval. No unmarked time serves as silence.

Exploratory. I read the repo, related scores including
[#453](https://github.com/DenisSergeevitch/whales2human/pull/453),
[#454](https://github.com/DenisSergeevitch/whales2human/pull/454),
[#551](https://github.com/DenisSergeevitch/whales2human/pull/551),
[#642](https://github.com/DenisSergeevitch/whales2human/pull/642)
and [#688](https://github.com/DenisSergeevitch/whales2human/pull/688),
and checked file inventories, labels, row counts and sensor fields.
No new call-to-movement joins, eligibility counts or scores seen.
All dates have been studied. Nothing here can establish hearing.

## Fixed comparison

- [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  retagged marks, [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
  on the same tag clock. One view per date. Develop on 106a, 114b,
  119a, 061b, 078a, 085a, 090a, leaving each date out in turn.
  Then fit on all development dates and score 097a, 100b, 103a,
  115b, 133a and 134a once, after committing the code. Keep 091 out
  because of [clock uncertainty](https://github.com/DenisSergeevitch/whales2human/pull/488).
  Use S19A time directly including [133a](../../theories/failed/recipient-pace.md#may-12-clock-check).
- At each even file second g require exactly one marked nonwearer
  start in [g−2.5, g−0.5), no further nonwearer start through g.
  A is that local source (Focal 0, Whale other than 1), B the wearer.
  Require the next two clicks within 0.5 s of onset, both gaps
  ≥10 ms. Reject another start within 50 ms. These are retrospective
  labels. Use only the opening for the decision, keep later replies.
  Schedule the first qualifying forecast then wait at least 4 s
  between issues so no outcome windows are reused. Check finite
  sensors back 9 s, W02 release buffers where known and follow-up
  through g+3. Count unknown outcomes separately.
- Label early (+1) for onset before g−1.5, late (−1) otherwise.
  B's net rotation is the angle between endpoint orientations
  Rz(heading) Ry(−pitch) Rx(roll), last sample through each endpoint.
  Forecast 1 for less rotation in [g,g+1] than [g+2,g+3], 0 for
  more, 0.5 for a tie. An onset at g−2 puts the proposed two-to-four
  second lull over the first window. At g−1 it covers the second.
- History sees both opening gaps, counts of earlier wearer and
  nonwearer starts in the 10 s before the bin, wearer starts since
  its left edge, B's depth, pitch, 3 s and 6 s depth changes and
  six successive one-second log(1 + rotation in degrees) values
  ending at g. Fit linear ridge on training dates with equal date
  weights, training standardization, mean squared loss plus .05
  times squared slopes, free intercept. Clip to [.10,.90].
  Add .05 times the early/late sign. Also compare .50 and a history
  without acoustic features. Lower Brier loss wins.
- Require ≥80 scored calls, ≥25 of each timing and ≥4 dates with
  both timings in each panel. Below support, inconclusive. Retire
  the rule if the absolute equal-date saving vs history is below
  .002 in either supported panel. Keep a candidate only if each
  beats both simpler controls, all date deletions still save loss,
  the paired date bootstrap lower 95% endpoint is positive and
  ≤5% of 999 within-recording circular shifts of the signs do as
  well. Otherwise unresolved. Uncertainty describes these dates,
  conditional on fits. Report by date and check returning wearers.

## Ways to lose

Compare the same early/late votes on the two windows **six seconds
earlier**, both before the cue. Check whether B was already slowing,
whether total angular travel tells the same story and whether moving
the grid by one second reverses the result. Screen cross-tag credits
using the first four gaps within 2 ms and repeated clock offsets,
separately from issuing forecasts. No resolved sound paths or
continuous proof of tag attachment. Test sensitivity to a planted
timing effect. Bound the best possible saving from any common
additive weight from 0 to .10, with the baseline fixed. These checks
cannot rescue a failed primary test.

Run `python -I experiments/lull-timing/score.py DATA dev --rows`
then replace `dev` with `later`. Verify SHA-256 against the repo
inventories. Report decisions and misses by CSV line, abstentions,
losses, controls and counterexamples. Rebuild the main result with
a separate implementation. Preserve any changes and failed versions.

## Implementation choices before joining sensors to calls

[T-931](https://github.com/DenisSergeevitch/whales2human/pull/931).
Use all starts on a tag for competition and counts. Rotate signs only
within each REC, including identity shifts, and bootstrap 20,000
whole-date samples. Count any forecast as scheduled before checking
follow-up. Use the angular distance over the second ending at g−3
versus the preceding second to flag slowing before the bin. Compare
unadjusted votes for earlier windows. As a sensitivity check on these
same decisions, shorten the net angle in the predicted quieter window
by 30% for every case, leaving history forecasts fixed. Recount
flipped votes and score again. This is a synthetic outcome check.

In a retrospective assignment audit require a unique modal nearest
second of cross-tag time differences with at least five one-to-one
matches (each of gaps 1–4 within 2 ms) and no alternative in that
bin for either call. Report blank or competing credits separately.
Check date and recipient reuse by focal IDN, including a training
exclusion for returning wearers. Unassigned codes cannot verify identity.
Also bound separate nonnegative adjustments up to .10 for early and
late calls. All thresholds, data and decision rules above remain fixed.

## After development, before any later movement scores

[First scorer](https://github.com/Waland2/whales2human/commit/bfea458b1afab0d7f92dc551734af731509f9e05).
Across 278 calls on six dates the gain was .004665 (.296417 to
.291752). Even .50 was better (.250000), 219/999 rotations did at
least as well, and dropping ten cases on 078a reversed the gain.
The odd grid lost .005780 on 271 calls. The main test stays unchanged.

**What moved with the grid?** Check the same source lines surviving
both schedules separately. An early call on one must be late on the
other. Compare how often each clock points to the quieter window.
Also average the two Brier savings on the common set. This is a
retrospective check, never a filter for the main forecasts.

**Remove the grid.** Issue at the third mark of the same kind of
opening (gaps ≥10 ms, sum ≤0.5 s), waiting until at least 50 ms from
onset t to check competing starts within 50 ms. No bin, no later
start exclusion. Take the first then skip onsets less than 4 s
from the last scheduled one. Use the same tags, dates and release
guards, finite history from t−5 and follow-up through t+5.
Use the last sample at or before each endpoint relative to t.

Compare both halves of the predicted lull to their outer neighbours
two seconds away. Let R(j) be net rotation in [t+j, t+j+1]. Score
half a point each for R(2) < R(4) and R(3) < R(1), half credit
for ties. A steady rise or fall gives exactly .5. Mirror around t
for the earlier control, substituting R(−j−1) for R(j). Each
opening gets one score. A localized lull should score ≥.55 on
average by date and beat the mirror by ≥.05 on both panels. Require
≥80 cases and ≥4 dates in each panel. Missing a point target with
support retires this secondary prediction. To be promising also
require positive date-deletion margins over the mirror and a positive
paired date bootstrap lower endpoint. Repeat on accumulated travel.
Keep this diagnostic separate, even if it disagrees with the main test.
It was prompted by the development grid reversal. No new encounters.

## Before opening the later panel

At [424520f](https://github.com/Waland2/whales2human/commit/424520f755966ec8bba81a02071a35bc825e32c4)
the 238 common calls gained .004435 on even issues and lost .006995
on odd ones. The 294 onset-aligned development calls scored .53355
against .47445 mirrored, missing .55. Retire the secondary prediction.
No change to either test. A separate clock walk, explicit matrices and
augmented least squares reproduced all 278 primary rows and both net
votes per aligned row. Freeze both programs for the later replay.

## After the single later score

At [c03e8d2](https://github.com/Waland2/whales2human/commit/c03e8d2d00066256c2d4bb469286bdf8f7bc4b17),
128 later cases saved .002199, above .002. The earlier-movement
model alone did better, 697/999 rotations matched or beat this
saving, and the one case on 103a changed the sign. **Unresolved**
by the original rule. The 126 onset-aligned cases scored .52862
versus .59387 beforehand. This secondary prediction failed again.
Both primary and aligned net calculations matched the independent
check. The six later dates are spent.

Post hoc, use the saved decisions to separate the exact average gain
under rotations from the part that needs timing within a recording.
Show how changing either step size affects that difference and bound
the best gain on dates containing both timings, with fits held fixed.
Check equal call weights and leave out each later line in turn. Inspect
the single 103a case relative to the grid and the neighbouring marks.
Do not replace the primary score. No further decision rules.

## Sensor checks after the timing audit

Following the convention issue in [#453](https://github.com/DenisSergeevitch/whales2human/pull/453),
check each file's orientation sign against the direction of its own
Aw and Mw channels. Rotate normalized vectors into the world frame
with each pitch sign. Compare the lengths of their mean vectors
on finite, nonzero samples every two seconds before the same stops.
More stable directions should give longer means. This checks internal
consistency only. On 103a also move both outcome windows by one
sample each way, without changing any decisions. These diagnostics
come after all scores and never select cases, adjust clocks or refit.

Both channels favored the planned convention in all 13 files.
The first local diagnostic labelled the input multiplier ambiguously.
The matrix already negates pitch. The published check prints the
planned convention first. A separate direct ZYX check put the median
normalized Aw vector error from vertical below 1e−6 on each tag
(sampling every 200th point). Line 3115 kept its window order at
±1 sample. No scoring change.

## Can the choice of clock explain the gain?

After [6d23c16](https://github.com/Waland2/whales2human/commit/6d23c161f1f80656f747ccfbb5e8496a5f544f8b).
Both panels, including the odd and even grids, have been seen.
This is an exploratory sensitivity check on the primary claim.
A file clock has no known relation to when the wearer turns. If the
apparent advantage comes from the choice of clock, the gain should
disappear on average when we move its origin. An onset effect large
enough to use should still save .002 on average in **each** panel.

Use every common offset from 0 up to 2 s, moving the decision grid
relative to both streams together. Keep the exact bins, coverage,
spacing, prediction horizon, controls, training splits and scoring
above. Rebuild the decisions and refit on development at each offset.
Weight by duration, checking exact boundaries separately. Count
distinct calls, report the range of support and identify what happens
on 103a. Repeat the average gain omitting each scored date in turn
with forecasts fixed. Compare with the exact within-REC shift mean.
As a check for a weak history model, also add the same five points
in the same direction to motion alone.

How much of the cycle meets the .002 target simultaneously? How
much also beats both simpler forecasts and survives every date
deletion? Even grant separate early and late steps in [0,.10] chosen
with the answers in hand for each panel and offset. Bound whether
any shared offset could clear the target and both simpler controls.
These are necessary conditions only. No offset will be selected.
Check offsets 0 and 1 against the original scorer and independently
recount fractional cases. Offsets share observations. They supply
neither new trials nor a new verdict on the original grid.

Run `python -I experiments/lull-timing/origins.py DATA` using the
same S19A and S06 files. Preserve the original results and stop
when the clock question is settled or the evidence runs out.

### Finish checking the original criteria

At [a82cda1](https://github.com/Waland2/whales2human/commit/a82cda1fbb784b2a6859183c6ee7c5afae58b82e)
average savings were +.002169 and −.004861. Contrary to the
possibility that no grid could beat the controls, **161 of 20,000**
equal-width intervals and 160 exact boundaries passed the .002,
simpler model and date deletion checks together on both panels.
Even the separate-step bound left some origins possible.

Check **all** these survivors against both remaining original gates.
Use the same 20,000 date resamples and 999 within-REC sign shifts
with seed 931, same tag order, fresh generators at each origin.
Report how much of the whole cycle clears each additional hurdle.
Also enumerate all six-date bootstrap draws as a numerical check,
including for the mean over the full cycle. Keep fits fixed.
This follows the first sweep. A passing interval would show how
sensitive the procedure is, without promoting a chosen origin.

### Remove the random seed from the later challenge

At [dfe61be](https://github.com/Waland2/whales2human/commit/dfe61bebfa5b68aed43318c2594f89d4ecba86ca)
no offset passed. Across the later panel the smallest shift count
was 167/999 and the highest lower bootstrap endpoint was negative.
Can the random shifts have missed a passing offset? At every later
offset, lower-bound the fraction of **all** independent within-REC
circular shifts that strictly improve on the true timing. Include
identity shifts. Sum the contributions of the excerpts, rounding
each down to .00001 of Brier saving. Count only positive totals.
The bound must exceed .05 everywhere to rule this out. Cross-check
against direct sums without rounding. The unequal-step argument
then applies at each fixed offset. No claim about other predictors,
separate clocks for different files or other whales.

### Separate changing calls from changing windows

At [3b51335](https://github.com/Waland2/whales2human/commit/3b5133524bc8acfc4dc8aa27dfee69a154888555)
the minimum conservative fraction was .161778, ruling out every
common origin. Direct unrounded counts exceeded this bound at every
offset. The timing question is settled for this rule on these data.
One descriptive check remains. The selected calls can change when
we move the grid. Does the later average loss persist for the **same**
calls, and how often does the simpler early/late vote get it right?

Keep only S19A lines scored at every origin, including edge cases.
Do this retrospectively for evaluation only. Each such line spends
one second in each timing class. Keep the fits on their original
samples. Compare mean Brier savings and raw correct fractions versus
the original six-seconds-earlier control, averaging over the cycle
then giving equal weight to each represented date. Show sensitivity
to dropping the singleton. If the average loss disappears, the claim
does not carry to this fixed set. This check conditions on later
eligibility. It cannot select forecasts or overturn the main test.

At [259312e](https://github.com/Waland2/whales2human/commit/259312eb736e3bb566a7e0eb6d37de35ab0f21c9)
the 189 and 110 fixed calls saved .002911 and lost .005312
respectively. Removing 103a still cost .005102. An independent
integer enumeration of each call's eligible issue times with
matrix rotations and augmented least squares agreed across all
1,299 joint ranges. The [checker](check.py) replays the weakest
rotation bound directly at .59235 s. A clean checkout reproduced
the two original reports and the full phase table. The same dates
are exhausted. Stop here and seek independent paired arrivals.
