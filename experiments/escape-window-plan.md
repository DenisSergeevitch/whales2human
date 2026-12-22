# Does the largest third gap predict another record?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [initial screen](https://github.com/weals-theater/whales2human/tree/2aecef71c55ded4e5d9725d2acae5d9941510f69/experiments/call-probes/intervals)
gave Brier .197714 to .188624 on S01 and .322985 to .282404 on S02.
The three secondary comparisons below also improved history in both
directions, missing other controls. We know related timing results
including #928. No new scores seen. This is a within-call question.

At mark four take intervals A,B,C in seconds, total S, sorted L,M,H.
In calls with at least five marks let g span the remaining intervals
up to mark eight. Expect a positive slope for each cue.

- Primary. C exceeds both A and B. Predict any g greater than H.
  Repeat predicting just the next gap above H without inspecting
  later intervals. Repeat again on calls of exactly five marks,
  restricting both training and testing. This last comparison is
  retrospective. Later count is never an input.
- Any tie among A,B,C predicts any exact match of g to A,B,C.
- (|B−C|−|B−A|)/S predicts fraction of g outside [L,H].
- Negative absolute log ratio of A and C predicts number of initial g
  strictly inside (L,H) until a boundary or the end of g.

Reproduce S01 and S02 transfers. Train separately on each. Test each
on S782M and S03 excluding dates in either training catalogue. Use
valid dates, original decimals, finite positive gaps through the
required endpoint, at least two eligible cases per date. For S03
use contiguous ICI fields from the first, with no further nonempty
fields for exactly five. Timings and rounding may vary by archive.

Compare the screen's log A,B,C,S and L/S,M/S,H/S with and without
each cue. For the deciding test add squares of those seven features
and signs of A−B, B−C and C−A to both models. Also compare a rule
using only the training mean outcome conditional on C's rank (number
of earlier gaps strictly smaller) for record forecasts. The cue is
exactly rank two, so any gain is a representation effect.

Use training scaling, ridge 10, free intercept, clipped Brier for
indicators and absolute error otherwise. Compare with training
prevalence or median and within-date rotations of the added cue by
floor(n/2) in source row order. Average losses equally by date.
Check labels and fits separately. Report omissions, failures and
95% ranges from 9,999 scored-date resamples with seed 42941.
Require ≥30 cases, ≥5 dates and ≥8 nonmodal cues, plus ≥8 per
class for indicators, in each side. Retire broad transfer for a
nonpositive slope or missing any control on a supported external
comparison. Require ≥1% gains over each, positive lower bounds and
omissions in both external archives from both training sources to
advance. Otherwise open. Require both fixed-opportunity repeats
for a claim independent of call length. No multiplicity correction
or inference of hearing.
