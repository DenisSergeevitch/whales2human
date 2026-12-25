# After the development score

[Original plan](short-return-plan.md). No change to that forecast,
eligibility or thresholds. On 330 S01 switches, B gain +.00115034
misses .002. Margin gain −.00206853, 206 to 204 correct orders.
All six margin scores worsened. Both time slopes were negative.
Excluding March 2 and refitting changed B gain to −.00686520.
S19A has 321 switches and B gain −.00425740. Its fitted slopes
nearly vanish. An independent recount reports 316 shared development
histories with identical outcomes, 41 changes in history predictors
and five different closing cues. We know from [#506](https://github.com/DenisSergeevitch/whales2human/pull/506)
that a short extra interval can change click indices. This motivates
the following diagnostics before evaluating them. No later or May
results yet.

## What contributes the gain?

Keep original B predictions. Group the per-case reduction in squared
B error by whether B starts at least 100 ms before A's restart, A
at least 100 ms before B's, or neither. Divide all sums by the full
scored count that day, then average dates equally. The sum must
reproduce the original gain. Print counts, distinct B targets and
ranges dropping one scored date without refitting. Show disjoint
triples of events plus their preceding B (four distinct rows per
history) separately. A gain confined to A-first histories cannot
support a direct handoff. Order is an outcome, never a predictor.
Show actual order errors and changes of classification. Compare
to predicting B first throughout as a descriptive check.

## What changed between annotations?

Join development B,A,next B,next A by tag and all four unique exact
start times. Compare source-specific fits on the same complete cases.
Separate a history change from a closing cue change by substituting
only S01 ln q into S19A in a diagnostic copy. Leave all input files
untouched. For each changed cue compare full gap vectors, identify
whether removing a single extra interval recovers the other vector,
and report the minimum gap and the closing gap. Find the largest
absolute log cue in each development panel. Show sensitivity to
excluding A rows with any gap below 1 ms in each panel (a stress
test only, not a physical boundary or repair). Also inspect the
largest absolute change in B gain from replacing just one of the
changed S19A cues, with the other rows fixed. This is an influence
check on observed results, never a new prediction or a choice of
the correct annotation.

## Transfer

After freezing code score the other panels once as in the original
plan. Use S01 development fits for sw103a and May. Carry the order
decomposition to the S01 later dates and check directional failures.
Do not extend the exploratory substitution to those panels.

## Two extra intervals at one ending

Development B gains by order sum to +.00115034. The contribution
from B leading by 100 ms was −.00105799 and that from A leading
was +.00200344. The common-sample B gains for S01 and S19A are
−.00203897 and −.00469095. A separate recount identified **two**
extra S19A intervals at positions 3 and 6 of line 779 vs S01 786.
The tiny last interval changes ln q from −.658 to −11.342. Replacing
only this cue gives −.00193055. The S01 duration residual is 2.9 µs.
The earlier [#506](https://github.com/DenisSergeevitch/whales2human/pull/506)
catalogue check counted exactly one extra interval by construction.

Before inspecting further source rows, extend the measurement check
over the **seven development streams only**. Join S01 to S19A by
unique tag and exact start, at least four clicks in each with all
gaps positive. Count every instance where deleting exactly two
intervals from S19A uniquely restores S01, and whether either is
terminal. Report the positions and times, agreement with Duration
residual within 0.1 µs and any changes to closing shape. For these
instances check [S81A](../SOURCES.md#s81a-april-annotations) AllCodas
by codaNUM2018, tag and onset. Compare counts, all gaps (within
0.1 µs), and whether the IPI fields bracketing each extra interval
are present, positive and equal. No inference of true click count.
Use no workbook values in a forecast. This diagnostic stays optional
in the replay. The previous forecast and hypotheses remain fixed.
