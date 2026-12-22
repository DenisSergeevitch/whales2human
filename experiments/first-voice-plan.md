# T-386 · Is a different voice predictive on the first opportunity?

2026-12-20 UTC · @vezmenov · exploratory follow-up to
[@Takexito's #386](https://github.com/DenisSergeevitch/whales2human/pull/386)
and [T-176](../theories/current/alternating-voices.md).
I read the plan, source and tables of #386 at 0395a4a. I know
the 32/91 vs 47/93 result, date table, examples, leave-date-out
losses, 26 later cases, and [checked its five missing outcomes](https://github.com/DenisSergeevitch/whales2human/pull/386#issuecomment-7895558257).
The parent predicted faster replies for similar voices. Here
test its observed **reverse** direction when forecasting only
once per previous wearer call. No first-opportunity counts or
scores computed yet. All dates already studied.

## Why this could fail

A wearer W can remain quiet through several further calls C
of one companion. A long pause supplies several negative labels
and possibly several versions of a single positive reply.
If a switch matters, a **different** C from the last nonwearer A
before W should also predict an earlier marked return when each
wearer turn only gets one chance. A second rival is that a change
in measured within-click spacing is unreliable, especially in
the more crowded windows. No biological identity claim.

## Comparison

1. Rebuild #386 eligibility on [S19A](../SOURCES.md#s19a-retagged-deployment)
   with dates by modal [S01](../SOURCES.md#s01-dominica-dialogues)
   match on codaNUM2018. Use the same seven development dates,
   group all same-date tag views, never bridge REC. Audit against
   184 known outcomes and five unknowns. Keep the parent masking
   for same-day cross-tag duplicates and count flags after issue
   separately. Show any incomplete intervals. Use decimal band
   boundaries with the parent's 1e-9 tolerance. Preserve the
   all-cue result.
2. Main forecast at the end of the **first** completed nonwearer
   C starting at or after W's end. Decide first by end time and
   file order, before testing voice or outcome. Do not substitute
   later calls, even if the first does not qualify. W must still
   be the latest completed wearer, within 30 s, and no new wearer
   may have started during C. A must finish at most 10 s before W.
   Use the parent's positive IPI medians with at least three
   values excluding 65535. Require A and C >.10 ms from W.
   C vs A ≤.05 ms means similar, >.10 different. Otherwise abstain.
   Require a marked W start in (0,3] s after C or subsequent
   annotation beyond three seconds for a known outcome. Unknown
   stays unknown. No inference of silence.
3. Predict a start using the parent's five timing and count
   features, logistic ridge with free intercept and unit penalty
   on standardized slopes. Train on other development dates,
   reselection within each sample, no voice feature. Add **.10**
   for different and subtract .10 for similar, clipping to [0,1].
   Compare to context alone and reverse direction. Hold each
   eligible development date out. Score later spent dates from
   April 2015 onward separately using the entire development fit.
   Compare squared probability error equally across contributing
   dates. Also report raw and date-stratified differences and
   number of distinct targets. Identify multiple credits for
   one return in the original comparison.
4. Require ≥40 known first opportunities with ≥10 per category
   across ≥3 dates. Retire if the fixed reversal loses or ties
   on adequate development support. A lead needs ≥.005 saved,
   each single-date deletion positive, ≥3 dates with both bands,
   the same direction in a strict voice check and ≥.005 saved on
   later dates with both categories represented. Otherwise
   insufficient. No promotion without new encounters.
5. Challenge the mechanism with the first three IPI values
   (all in 1–7 ms and range ≤.30 as in #176) on A, W and C.
   Reapply the same bands. Test the first voice-eligible C
   instead of first C and a rule giving every W equal total
   weight in the original all-cue scoring. For a conditional
   timing control shuffle C's similar/different flag within
   tag and REC 9999 times, seed 386. Check excluding the dominant
   2 March date from training and scoring. Independently rebuild
   the main decisions and results from source.

## File details before scoring

The parent pads missing ICI fields with zero. Preserve that for
the audit only. In primary and strict samples reject the entire
REC if any coda has missing, nonpositive or unavailable required
gaps. No artificial completions. Preserve original duplicate
masking across views before rejection. A simultaneous competing
wearer start at the issue time vetoes the case. Apply the parent's
overlap screen and also exclude an ongoing wearer coda if it
started earlier than C. No skipping the first completion for W
because its pulse spacing is ambiguous. In first-eligible mode
choose after the voice and history screens but before inspecting
the target block or response. Equal-W scoring uses the original
all-cue timing forecasts and weights each known case by inverse
multiplicity of W within date. For the check dropping 2 March
exclude it from both the fit and evaluation. Shuffle flags on
known first decisions, leaving the timing fit fixed.

## After development, before later scoring

Reproduced 32/91 and 47/93. Only 118 previous W calls and 71
distinct positive targets. First with complete REC gave 10/21
vs 10/24 and .35768 → .36299. The strict check also lost, but
dropping 2 March changed the sign of the score difference. The
raw difference changed direction from the full sample. Rejecting
whole records for incomplete gap sequences excluded 899 candidate
rows. One REC alone has 838 total rows and spans 10,515 s.

To separate the filters cross all vs first, complete REC vs the
parent times. In this diagnostic precisely retain the parent's
overlap screen for both modes. Check local completeness by keeping
the original selection but masking incomplete intervals in the
immediate history or outcome, from min(A start, t−30) to t+3,
using the larger of measured duration and summed available gaps
for the mask only. Require also a later annotation by t+30 for
negative outcomes as a coverage check. Do not infer continuity
across a long gap. Count outcomes repeated by different C given
W, and quantify what is lost if measuring voices by the first
three pulses rather than the whole call. Check a constant
half-probability benchmark and dropping 24 April because that
date has only similar voices and high error. No change to the
primary rule or later comparisons.

## Later result and verification

The main later score improved .344357 → .291975 but only two
cues were different, no REC contained both categories, and .5
scored .25. The within-REC shuffle could never change a label.
Add the same voice adjustment to .5 to check the dependence
on this weak timing model. Check how often the initial parent's
start-only veto admits cues inside a longer wearer interval.

In the checker I initially used the wrong Newton gradient sign,
which prevented convergence. After correcting that implementation
I compared the parent overlap rule to the stricter primary set
and got six extra development cases. Each C sits inside a longer
wearer call which began before C. Use the strict rule for the
independent verification. Retain the original rule in the two
factor comparison. No changes to the first implementation.

For the parent comparison also enumerate cues wholly inside a
wearer call on all 184 and 26 known rows. This review check was
added after finding the six inside the first, complete subset.

## Completion audit for review

At [review](https://github.com/DenisSergeevitch/whales2human/pull/388#pullrequestreview-6432872222)
the initial plan was still the public head. The completion rule
in 8f109ce predates scoring. A row is complete only if the
required nClicks−1 intervals are present, finite and strictly
positive. W ends at onset plus their sum. Otherwise the entire
(tag, REC) is ineligible for primary scoring. Line 396 never
supplies a W end. The history is never resumed in that REC.
C is consumed at its first completion before vetoing a wearer
onset in [C.start, C.end] or a wearer active at C.end. In
particular, a C entirely inside a longer wearer interval
cannot pass and is never replaced. Verify line 396 and all
excluded records explicitly in the second implementation.

## Parent revision

After #388 was ready, [@Takexito's update](https://github.com/Takexito/whales2human/blob/ecaf9341eb9bafde23b3e7751ffa747091134a1d/theories/failed/voice-reply.md)
reported the same 14 nested development cues plus an incomplete
history removing line 397. Its new denominator is 169. Recount
those exclusions in the checker. Since their verdict also depends
on a numerical band tolerance, test the primary first-choice
results without wearer's or incoming voice tolerance. Compare
with exact decimal thresholds on the reported IPI values.
Do not change the frozen forecast.

The exact and unrounded binary comparisons left the first
decisions unchanged. A source check then found three tags whose
IPI values fit 1/125 ms instead of 1/120 ms. Compare with
rounding each IPI to the closest tick on its tag's apparent
grid, taking medians and applying the original inequalities
in exact rational arithmetic. Count the effect on both the
revised parent and the first decisions. The lattice is inferred,
not proof of the hardware clock.

## Independent review of the timing discrepancy

After [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/388#pullrequestreview-6432978764),
I tried replacing the audit's summed gaps with the Duration
column. I also checked the larger of those clocks, rounding,
omitting bad rows, and changing the recent count window or
its role filter. Using Duration for incomplete rows reproduced
all three reported differences. Varying one bad row at a time
implicated lines 465 and 3368. Add an explicit two-line replay.
This is a post-review reconciliation of already seen scores.
The frozen primary choices and forecasts stay as before.

## After reviewing #416

[Cross-check](https://github.com/DenisSergeevitch/whales2human/pull/416#issuecomment-7896983595)
on the same data. The S19A rows with zero among the first
nClicks−1 gaps can contain further positive values after that
prefix. On 11 of the 14 incomplete rows, the first nClicks−1
positive intervals across ICI1–40 sum to Duration within 1e−7 s.
Seven also agree gap for gap with the S01 dialogues. Rows 396,
1637 and 1802 are still short. Keep the primary analysis as
recorded. As a sensitivity, restore only those 11 before
rebuilding cross-view flags, exclusions, first opportunities
and both scores from scratch. Retain the whole recording veto
where any remaining row fails. Do not repair IPI fields or
change the treatment of microsecond intervals. Compare the
40 stored times of line 396 with S01 rows 400–402 but never
reintroduce that recording here. These checks are exploratory
on previously analyzed calls.
