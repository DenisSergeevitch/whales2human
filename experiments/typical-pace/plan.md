# T02 · Which pace is worth borrowing?

2026-12-22 · @Nafarion with OpenAI Codex. Exploratory. In #1260,
shrinking toward a typical period helped on seven dates but lost
on both May days. #1195 tested gap shares, #1201 matched known
names and #1122 ranked types. Here predict absolute time, separate
the clocks and ask who supplies a useful reference. All panels
have been studied. We checked schemas, assignment counts and related
work before this plan. No fresh replication or listener inference.

## H1 · Return after an unusual period

At a marked start forecast the next same-label start within the
same REC or worksheet. Use [#1224](../onset-order/score.py) S01
seven development views, excluding six spent dates. Check S19A
103a and the two S04 days separately as in #1260. Use intact runs
of consecutive nonoverlapping start intervals of 1.5–8 s. Break
at invalid links. Require at least three intervals for comparison.
Only score bounded next intervals. Never skip a missing target.
Labels and segmentation are retrospective. No claim of silence.

Use the median of other dates' date medians of valid periods as
center (all S01 dates for later panels). When the current period
differs by at least 20% from center, predict halfway back. Compare
absolute error with repetition and center alone. Count next periods
closer to center. Chance already favors a return after an extreme.
For each issue compare both the return rate and the gain over
repetition with all other intervals in that same run as possible
successors, excluding the current position. This conditional shuffle
keeps each run's timing distribution. Require 50 opportunities on
four dates, 100 ms improvement against repetition, a win over center,
and at least five points more returns than shuffle. Check high and
low separately and leave each date and both FORK dates out, refitting.

## H2 and H3 · Whose typical interval?

S19A focal start periods on the same development tags offer only
one repeated wearer (FORK in 078a and 085a) and one unit with
different wearers on separate dates (A in 106a and 061b). Omit
conflict dates 119 and 090 and incomplete excerpts per #1240.
Compare both directions against the median of other units' date
medians excluding the tested unit. Report absolute errors. Require
five repeated individuals or three groups for any generalization.
This direct check is underpowered by design.

Separately ask about the mean interclick interval **within** a series.
Use [S01 historical](../../SOURCES.md#s01-dominica-dialogues) 2005–10
and the existing [#1195 filter](../individual_repeat.py) for assigned
1+1+3 and 5R1 calls, positive intervals and duplicate exclusions.
Predict the median pace for a caller, date and type from other dates
of the same type. For H2 use the same caller vs other callers of
the same unit. For H3 use other callers of the same unit vs callers
of other units in the same clan, excluding the target individual
from every reference. Use medians across dates per donor, donors
per unit and units for the outside baseline. Require both options.
These are retrospective comparisons conditional on completed type.
Check earlier dates only, different years only, separate types and
pooling both types without type labels. Use [S782M](../../SOURCES.md#s782m-mediterranean-dialects)
Hellenic positive-gap rows for a separate H3 check by probable unit,
date, type and count, holding out dates, then years. Exclude UNK
and compound labels Zakpylos and PylosVeneti. No caller IDs there.

Use mean absolute error in ms, equal opportunities within date,
then dates equally. Show date deletion ranges, remove each target
caller or unit in turn and recompute references. Require 10 target
dates, five callers for H2 and three units for H3, at least 2 ms
improvement and positive gain under deletions and supported checks.
Require positive H1 gains and excess return under deletions and
on later dates with at least ten opportunities. Sparse tests remain
inconclusive. Retire rules missing gates. No search for cutoffs.
Independently recount and compare scores. Replay from original
hash-checked tables with `python3 -I experiments/typical-pace/run.py "$D" --details`.

## Challenges after primary scoring

H1 yielded 77.77% closer vs 76.86% shuffled. H2 within series
gave 29.20 vs 39.47 ms, H3 gave 39.93 vs 32.13 ms. No change
to the gates. On the same S01 data only, before checking further:

* Require an actual change outwards, from a less extreme preceding
  period. Compare the next with all eligible run positions except
  the two defining the change. Show acceleration and slowdown.
* H2 might just match recording conditions. Compare self with one
  peer from the very same reference date and type, averaging absolute
  errors of matched comparisons within target then over dates. Also
  restrict to past and other-year reference dates separately. Check
  whether one unit dominates by removing it in turn.
* H3 may favor the outside pool just because it has more donors.
  Compare one same-unit peer date against one outside peer date,
  averaging losses equally over possible dates per donor, donors
  per unit and units. Also compare H2 with this one-reference rule.
  As a further control, permute caller labels by date within unit
  and type where at least two callers were recorded. Check whether
  the H2 gain survives random reference assignment (999 seeded draws,
  fixed true targets and donor eligibility). Treat this as a diagnostic
  of swap coverage and sensitivity, without an inferential p-value.

These are exploratory checks with no claim of independent confirmation.

In the diagnostic the 120 outward slowdowns gave 90.79% closer
vs 81.36% by date. The 148 accelerations went the other way.
Before interpreting the asymmetry, apply the same two-history control
to the already seen later dates and check one-date deletions on S01.
Keep thresholds unchanged. Record excluded short histories. No new
test set. For H2 the matched reference gain fell to 1.62 ms and
reversed across years. Treat personal stability as an open question.
