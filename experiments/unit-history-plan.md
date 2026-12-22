# What survives beyond a unit’s most recent observation?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory archive study.
Read the source ledger, metadata, previous research (especially #767) and
coverage before this plan. The new scores have not been seen. Reuse
[S82R](../SOURCES.md#s82r-recording-identifiers) historical keys 1–4930
only. No later deployment or dialogue rows, no interpretable clock within
these recordings. These are properties of annotated calls. No direct-path,
caller, hearing, response or translation inference. Dates may share whales.
Remove every copy of a complete gap vector duplicated on a date, even if
the codes disagree. Gaps stored as integer tenths of microseconds. Challenge
with all rows lost to this exclusion restored. Give calendar dates equal
weight, averaging unit results first within date. Require ≥6 dates from
≥2 units per prediction and all required gains positive in each single
target date omission with forecasts held fixed. Preserve failed tests,
show examples, check dependence on units and recompute independently.

Use named five-click trains only (positive intervals, final token of
ELKI2name other than NOISE). Keep unit days with ≥5 such trains. Before
each date, take the last eligible date of this unit (L) and at least
two older eligible dates (O). O is the equal-date mean frequency vector.
G averages all strictly earlier eligible days of other units. Use the
five names in #767. No use of the target sample size except for
eligibility and scoring. All four test the next eligible observed day,
ignoring unrecorded occasions. #767 predicted the full vector using
L. #82 predicted fast openings by individual and #204 tested replies.

1. **H1 · durable leader.** If a signature outlasts an encounter, O's
   modal name should cover more target trains than G's, by ≥5 percentage
   points. Split all modal ties equally. Also report L for scale.
2. **H2 · sustained change.** The largest absolute coordinate of L−O
   selects a changing name (alphabetic first in ties). Require a change
   of ≥.10. Predict its target share halfway from O towards L. Require
   ≥.02 smaller absolute error than O and lower error than L. A transient
   recording context predicts return to O.
3. **H3 · reappearance.** For each type missing in L with O positive,
   forecast whether it occurs in a uniform draw of five target trains
   without replacement. Predict the fraction of older days containing
   it in such draws, computed exactly from counts. Compare with five
   independent draws at O frequencies and with L (always absent).
   Average expected Brier losses equally across candidate types.
   Require ≥.005 gain vs independent and positive gain vs L. Clustering
   predicts fewer appearances than independent draws.
4. **H4 · within-day concentration.** Predict the probability that two
   distinct target trains have the same name. Add to the dot product
   O·O the mean excess of older observed pair equality over O·O,
   i.e. predict mean observed older equality. Require ≥.02 lower mean
   absolute error than O·O and lower error than L's observed equality.
   Persistent changes among days could cause this gain without any
   persistent local tendency to repeat.

Report an additional strict analysis requiring no repeated known individual
codes across older and target observations by excluding those target rows
(plain four-digit IDN only, ≥5 remain). Anonymous rows can repeat a whale.
No change of thresholds or promotion based on this check.
