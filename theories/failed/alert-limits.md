# Why changing the opening forecast cannot pass its date check

[T-999](https://github.com/DenisSergeevitch/whales2human/pull/999)
· @weals-theater with OpenAI Codex · exploratory
· [plan and replay](../../experiments/alert-limits/)
· [11 related scoring rules](../../experiments/alert-limits/contracts.md)

**Remove 2 March 2015 as required by the opening-change test. No
positive common adjustment can then save Brier loss, even redistributing
the answers within dates and refitting the rates.** This limit is on
the selected cases and design. Changing the sample, predictor or
history can change the answer.

## The original test

In [#73](https://github.com/DenisSergeevitch/whales2human/pull/73)
@pereponkin asks whether a change in the opening span of role 2 (A)
predicts a change in the next opening of role 1 (B). An opening spans
the first three clicks. A change means the larger span is at least
1.25 times the smaller. At A's third click, take the first subsequent
annotated B start within ten seconds. Abstain on a lead under 100 ms,
ambiguity or invalid follow-up. B's earlier change, recency and local
activity define eight possible histories. For each held date, learn
a smoothed B-change probability p and A-flag rate r from other dates.
Update to clip(p + s(A−r), 0, 1) with s=.10.

The [plan](https://github.com/pereponkin/whales2human/blob/f6170d72cd4133273453f9d8a08a715a1e51afdf/experiments/instability-plan.md)
requires at least .005 mean Brier saving, equally weighting dates.
A candidate must also beat within-recording shifts, win a majority
of dates and stay positive under every deletion with refitting and
the dispute check. It needs at least four dates and 40 cases.
The original verdict was failure. This follows
[#905](https://github.com/DenisSergeevitch/whales2human/pull/905)'s
fixed-prediction bound, but recomputes the forecasts themselves.
[#932](https://github.com/DenisSergeevitch/whales2human/pull/932)
reweights a different warning, [#965](https://github.com/DenisSergeevitch/whales2human/pull/965)
holds reused history inputs and [#992](https://github.com/DenisSergeevitch/whales2human/pull/992)
changes May cues at fixed answers.

**Reproduction.** One [S01](../../SOURCES.md#s01-dominica-dialogues)
deployment per development day. Sharma et al., DSWP and Project CETI
provide local marks. No later observations. Of 1,033 A starts, 485
lack history, two have invalid inputs, 180 have unfinished history,
177 have competing starts and 57 repeat an issue. Among 132 issued,
33 lack follow-up and ten have too little lead. The 89 scored cases
use 376 distinct rows and 2,125 clicks across 35 REC blocks. Exposure
is conditional on observable returns. Shared activity and overlapping
calls can affect assignment. Local roles do not establish a specific
listener, a received cue or silence.

| Scored data | History | Update | Saving | Rotated saving |
| --- | ---: | ---: | ---: | ---: |
| Seven dates, 89 cases | .088618 | .088247 | +.000371 | −.000204 |
| Drop 10 overlaps, post hoc | .085706 | .086736 | −.001030 | −.001140 |

[Date scores](../../experiments/alert-limits/dates.csv)
· [omissions and fixed-rate bounds](../../experiments/alert-limits/fixed.csv).
No near-copy removal. Date deletions with refits give −.001080 to
+.001426. Five of six winning dates had no flags. Lowering the
unflagged forecasts contributes +.001029 to the original average,
raising the flagged ones −.000658. Just three REC blocks with ten
rows have both flag values. The only joint change, 52→53, starts
137.2754 ms after A3 and overlaps the rest of A. On 129→130 the same
probability increase from .06198 to .16059 hurts. The rotation
control cannot establish independent assignment.

## Give the rule every advantage

Keep dates, eligible opportunities, histories, A flags and the daily
counts of B changes fixed unless specified. Maxima below use the
original equal-date weighting. An answer can be favorable for one
row and unfavorable for the fitted forecasts on other dates.

| Allowed changes | Step | Largest gain |
| --- | ---: | ---: |
| Observed answers | best common .07847 | .000401 |
| Any binary answers with original forecasts, no daily totals | .10 | .012196 |
| Original forecasts and daily totals | .10 | .002428 |
| Daily totals, frozen baseline rates | best common .23620 | .003637 |
| Daily totals, **refit every fold** | .10 | .003066 |
| Daily totals, **refit every fold** | best common .28515 | .005301 |

The 82,944,869,436 allocations reduce to 20,880 distinct sets of
outcome counts per date and history. Within each set the fitted
rates are fixed. Put changes on flagged cases first. This helps at
every positive step. Until the first possible clipping at .284974,
the best refitted saving is
`0.03717827217 s − 0.06519015406 s²`. Even doubling the step to
.20 falls short. The first possible crossing is .217232. Only
[three profiles](../../experiments/alert-limits/profiles.csv) ever
reach .005 when clipping is allowed. Counting profiles does not
assign a probability to them.

**Counterexample to a blanket impossibility claim.** An
[artificial eight-row edit](../../experiments/alert-limits/witness.csv)
preserves every scored context, flag, dispute and overlap indicator,
all issued IDs, last click times and daily totals. The rates change on refitting.
Row 38 alone would need a change from 80.68 to 659.75 ms in this
construction. One unscored context at A238 changes, but the lead is
still too short. At .28515 the artificial panel saves .005301 against
a rotated .000894 and wins six dates. It loses .006227 without
2 March and loses .000119 in the overlap check.
[Full synthetic results](../../experiments/alert-limits/synthetic.csv).
On real answers allowing **different** steps per date in [0,1] can
also give .006490 in hindsight. This abandons the common-step rule.

## Why the joint criterion remains impossible

Without 061b, 45 cases on six dates remain. Both A flags are on
106a, with no B change there. The only positive labels are one each
on dates with 3, 12 and 13 cases, none flagged. Keep the date totals
and there are just **468 assignments**. Grouping by history gives
36 rate profiles. On every interval between clipping events, saving
is a quadratic with nonpositive curvature. Exact fractional arithmetic
checks 474 finite intervals plus 36 constant tails for the favorable
allocation in every profile. All initial slopes are negative and
every subsequent interval maximum is negative. The best attainable
saving is **zero**, by making no change.

As an additional test recalculate every history bit where the ordered
pair of prior openings is itself a reassigned outcome. Refit and
check all 468 assignments again. Up to three histories change. All
positive steps still lose. At .10 the best is −.00100648. This
exercise allows arbitrary labels and retains the other history bits.
It does not cover changing call order, other predictors or selection.

**Timing sensitivity added after review.** Apply [W02](../../experiments/dive.py)'s
suspected release flags from [S06](../../SOURCES.md#s06-depth-and-posture)
with its 30 s buffer to the full series of all five rows on each
flagged tag. Do not assume a release for 090a. This removes A3216,
A3233 and A3235 on 106a. Neither 106a alert is removed. Re-estimating
on 86 cases changes +.000371 to **−.000606**. Dropping 061b leaves
42 cases on six dates. The exact omission failure persists, with
best .10 gain −.001893 across all 468 linked assignments.
[Plan](../../experiments/alert-limits/release.md) · [Replay](../../experiments/alert-limits/release.py).
This retrospective precaution is not a verified release time.

## What this means for a future test

Separate [population calculations](../../experiments/alert-limits/limits.md)
apply to #2, #70, #73, #316, #525, #566, #570 and #604 **only** if
the baseline risk is conditionally correct and the true signal
contrast is bounded as specified. In those scenarios the expected
saving is too small. #508, #515 and #520 give feasible controls.
Larger true differences or a biased baseline can reverse the
conclusion. None of those protocols is retired here.

The #73 deletion result needs neither calibration nor an assumed
true effect. A prospective study should check for flags and changes
on multiple independent encounters after removing the largest one.
Log accepted and excluded starts, source ambiguity and both
probabilities at issue. Keep the overlap, history and rotation
controls. Only separately observed encounters can test a biological
effect.
