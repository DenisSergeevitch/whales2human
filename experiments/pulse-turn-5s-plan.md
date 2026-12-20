# Does a change inside another whale's clicks predict a turn?

@khakhulin with OpenAI Codex · Exploratory plan before measuring turns

A click contains several pulses. [Sharma et al.](../SOURCES.md#s01-dominica-dialogues)
describe inter-pulse interval (IPI) as one aid to source assignment. My
prediction is that a **larger change in pulse spacing** between consecutive
incoming openings forecasts a larger reorientation of the tag wearer in the
next five seconds. A change could reflect a different voice or sound path.
The strongest rival is that movement already underway changes the received
sound and predicts the next turn. A common dive or social bout can drive both.

This extends [T01](../theories/current/dive-intention.md) to a different
movement. [#13](https://github.com/DenisSergeevitch/whales2human/pull/13)
and [#39](https://github.com/DenisSergeevitch/whales2human/pull/39) studied
spacing **between** clicks on overlapping data. I saw the launch reports,
open PR summaries including those turn results and the [role ambiguity in
#21](https://github.com/DenisSergeevitch/whales2human/pull/21), tag file
metadata and annotation fields, counts and example values. I have not scored
this cue or inspected sensor traces. The dates are already known to the project.

## One opportunity

- Use Assayag et al. [S19A retagged table](../SOURCES.md#s19a-retagged-deployment)
  (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
  and [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture) at 10 Hz.
  One instrument per [development date](README.md#which-recordings-count),
  in order 106a, 114b, 119a, 061b, 078a, 085a, 090a. Skip all six spent
  dates. Reserve sw16_103a (12 April 2016) for one transfer after freezing
  the implementation. It is separate from training but also used in #39.
- A is a marked non-focal source (Focal 0, Whale >1, IDN 0). B wears the
  tag. Compare to the immediately preceding non-focal start on this tag,
  in the same REC and at most 15 s earlier, even if its role differs.
  Require both first triples, with the earlier triple complete before A
  starts. Each IPI must be 1–7 ms with range ≤0.30 ms per triple. Use the
  absolute difference of the two medians. Never use future call length or
  inferred replies. Annotations are retrospective and may use IPI themselves.
- Forecast at the first 100 ms tick at least 20 ms after click three at the
  recorder. Reject either opening if another row marks a click within 2 ms
  of its first three, or has the same two gaps within 2 ms each and starts
  within 1 s (possible copy). Use only marks available by the decision.
  Reject tied starts. These screens cannot prove direct paths or hearing.
- Require finite pressure, heading and pitch from 20 s before onset through
  5 s after the decision, obeying [release buffers](dive.py). Keep the
  first eligible decision, then require ≥5 s since the last kept one.
  Group all recordings of a day together. No inference of silence.
- Measure the angle in degrees between the forward vectors from pitch and
  heading at the decision and 5 s later. This measures a net change in
  orientation, with no knowledge of the bearing to A.

## Locked comparison and decision

Predict log(1 + angle in degrees) by ridge regression, standardized on
training rows only, penalty 10, free intercept. Include prior 1 s and 5 s
angles ending at the decision, both prior 5 s angles in the 10 s before
onset, depth, pitch, vertical speed over 5 s, counts of focal and other
starts in the 15 s before onset, time since the previous other start, role
switch, the two opening gaps of each triple and the two IPI ranges.
Add only the IPI change. Score mean squared log error (sum of squared
residuals divided by decisions), averaged equally across held-out dates.
Leave each development date out in turn. Refit on all seven for transfer.

Report every exclusion and all forecasts with row locators, gains by date,
wins and losses, deletion of each date with refitting and all date sign flips
of the paired gains. Rotate the cue cyclically within each tag and REC
(999 independent draws, seed 17, refit, upper tail with add-one correction).
Check if the cue already predicts the 5 s angle ending just before onset,
using motion history shifted back to that endpoint. Stress-test attribution
by keeping same-role pairs only and clock alignment by moving the sensor
readout one second each way. These checks cannot create a success.

Require ≥100 development decisions on ≥4 dates and ≥10 on transfer.
With enough data, no improvement in either primary stage defeats this
forecast there. For a candidate require ≥5% lower error **in each stage**,
positive full-training cue slope, positive gains after each date removal,
development one-sided sign and rotation tails ≤0.05, a weaker relative
pre-call gain, and positive same-role and clock checks. Otherwise call
smaller or unstable gains inconclusive. No tuning on transfer.

Run from the root with NumPy and SciPy using
`python3 -I experiments/pulse_turn.py "$D" --details` for development,
adding `--transfer` for the reserved score. Check source hashes, independently
rebuild the decisive cases and report misses. Keep inputs outside the tree.

## Implementation decisions before opening sensor traces

Some development rows have zero gaps inside the stated click count. Read
consecutive positive gaps up to the first missing or nonpositive entry,
ignoring total count. Check competing marks across the entire deployment,
including other REC labels. Count ties on either start, and require the
prior triple to be complete strictly before the current start. Use the last
sensor tick strictly before onset for pre-call angles. At the decision use
raw depth, pitch in radians and signed five-second depth change per second.
For the pre-call check move all motion features back to the beginning of
that pre-call window. Clock checks move the entire sensor timeline and keep
the same cases with coverage. Refit each sensitivity separately.

Use population SD for scaling. For rotations, draw independently for each
REC including identity, keep singletons fixed and compare the same
date-average gain. Also rotate the transfer set with training fixed to ask
if local alignment there matters. Date deletion refers to development.
Missing support on the reserved date cannot rescue a development loss.

## Development score and lock for 12 April 2016

At `4866217`, 471 decisions across seven dates gave 0.30612979 baseline
versus 0.30626067 with the cue. The upper rotation tail was 462/1000.
This is a loss with adequate support. Freeze all coefficients by fitting on
those same development rows. No change to the script except its name.
Use `python3 -I experiments/pulse_turn_5s.py "$D" --details --transfer`.

While scoring, two related drafts appeared in the queue.
[#59](https://github.com/DenisSergeevitch/whales2human/pull/59) uses
cumulative turning and [#60](https://github.com/DenisSergeevitch/whales2human/pull/60)
uses a threshold. Both use three seconds. This five-second continuous
test shares recordings. Rename both files to avoid colliding with their
paths. Treat the shared material as reanalysis.

## Independent measurement challenge before linking views

The two three-second plans also rely on pulse spacing. Can we even recover
the same **change** from different recorders? I have seen the primary scores,
tag metadata and some pulse values, but have not matched calls across tags.
This diagnostic uses other views on development dates only. It cannot change
the forecast decision. Link by click timing alone, blind to IPI and role.

- Use all tag pairs on each multi-tag development date. A candidate link
  matches the first four positive inter-click gaps within 2 ms each. Require
  unique matches in both directions within that tag pair. For a comparison
  of two links require the same order, starts ≤15 s apart on each tag, the
  same REC within each tag, and onset separations agreeing to 20 ms. Require
  another unique link within 120 s of the first with offset within 0.10 s,
  excluding both calls. Offsets may differ between deployments.
- Use consecutive linked calls, first three IPIs valid and stable by the
  original rule on both tags for both calls. Compare absolute median changes.
  Show all matched rows, agreement on a ≥0.20 ms change (the screen in #60),
  direction of signed changes and the largest discrepancy. Count pairs
  straddling the threshold even with a 0.05 ms buffer on either side. Check
  for identical readings and ambiguous role assignments. Report cases with
  a non-focal pair in the actual forecast separately.
- As a decoy, reverse the order of the four gaps on the second recorder
  before matching, keeping the time and pulse structure intact. Also test
  1 ms gap tolerance. A repeated rhythm, a copied annotation or different
  paths may explain a match. These comparisons concern measurement only.
  Treat reused rows or tags as dependent. No species-level test.
- Extra forecast checks on development only, fixed before running them.
  Hold out both dates from the same named wearer (078a and 085a) together,
  and require independent agreement of opening marks with the overlapping
  S01 release (both roles and starts and each gap within 2 ms, unique on
  that tag). Refit on the subset. These are challenges to the failed score.

## After the one transfer score, before explaining its gain

The reserved date gave 0.53740822 versus 0.52352900 (16 wins out of 22,
2.583% lower error, simulated rotation tail 5/1000). Same-role refitting
lost 0.606%. The 5% floor failed. No alternative prediction or refit on
transfer. With the original fit fixed, enumerate **all** within-REC
rotations, then rotate only among calls with the same role-switch status
in each REC. Count ties as favorable to the null. Decompose the gain by
switch and recording, omit each recording and compare prior and subsequent
movement in influential examples. The second rotation conditions on a
potentially circular attribution and may have few degrees of freedom.
These are post-score diagnostics. No choice of subgroup replaces the score.

## After matching the other recorders

At `5f28723`, 183 pairs passed the two-recorder screen. Nine crossed
both margins. Rows 3554–3555 and 3648–3649 were especially close in click
timing and the former contributed to the forecast. Check those locators
in S01, compare all five pulses per call as a sensitivity, and test a
specific rival. Could multiplying all intervals in a call by one constant
map both the inter-click and the inter-pulse intervals between recorders?
This is a selected measurement example. It cannot identify the correct
pulse, the cause of the difference or a particular animal. Repeat the count
over pairs marked non-focal throughout and over pairs used for forecasting.

## Two recipients of the same calls, before loading the other sensors

An exploratory diagnostic after the failed forecast, the two-tag matching
and the recorded-audio checks. A receiver-specific change might still
predict which wearer turns more. I know the 68 matched pairs, their pulse
values, some first-tag outcomes, and the available instrument names. I have
not inspected the counterpart motion records on these three dates. Dates
and recordings are reused. This cannot promote or rescue the original rule.

- Score each tag separately by the original procedure. Add S06 119b,
  078b, 078c and 090b for evaluation only, using the same release buffers.
  Intersect decisions with the 68 matched pairs marked incoming on both
  tags, requiring **both** the previous and current rows to match on each
  side. Report all attrition. The retrospective matching uses later clicks,
  so it defines a diagnostic subset only. It cannot enter any prediction.
- For each date train the original two models on the other six development
  dates only. Score the difference in log turns between wearers against
  the difference in their predictions. Compare mean squared error with
  movement and context, with each tag's own cue, and with the two cues
  swapped for just that pair at prediction time. Average within date then
  equally across dates. Repeat for movement before onset. Count whether the
  larger change went with the larger residual from the baseline. Report
  each date and delete each date from the evaluation in turn.
- A local cue should beat baseline and the swap on each date, with less
  relative gain for prior turns. A loss defeats this explanation here.
  Few paired decisions, inconsistent gains or unresolved source assignments
  preclude confirmation. Report prior and subsequent five-second angles
  for all seven buffered disagreements with coverage, flagging pairs
  excluded from prediction. Shared calls and overlapping movement windows
  make these examples dependent. No identity or hearing inferred.
