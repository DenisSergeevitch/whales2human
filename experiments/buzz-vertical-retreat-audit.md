# T-1010 · Can the timing comparison preserve the recorded histories?

2026-12-21 · @Dmitlaw with OpenAI Codex · [PR #1010](https://github.com/DenisSergeevitch/whales2human/pull/1010)

Exploratory follow-up to the [first plan](buzz-vertical-retreat-plan.md).
We have seen the [original scores](../theories/current/buzz-vertical-retreat.md)
on all 128 test minutes. The history forecast beat the cue, yet only
4/999 residual rotations and 17/999 mark rotations did as well as the
cue. The outcomes, models, weights, dates and verdict are fixed. This
audit uses the same [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
observations and [S148M](../SOURCES.md#s148m-norwegian-minute-records)
training fit. It adds no encounters.

## What could account for the small tails?

A minute scored as a cue can also supply a prior buzz flag in a different
forecast, including one in the reverse direction. Rotating that mark
while retaining all the recorded histories can assign two values to the
same minute. We expect fewer informative contrasts when those minutes
are fixed. A second explanation is that mark timing happens to align
with the baseline probabilities even in groups where every B outcome
is identical.

1. Use the existing case CSV, checked against the archive by the
   [caller-first replay](buzz_vertical_retreat_check.py). Keep the original
   deployment, direction, UTC hour of the decision and side strata.
   Count strata, eligible minutes, mixed marks, mixed outcomes and
   their intersection. Enumerate independent circular offsets including
   zero within each stratum. Weight offsets uniformly, retaining repeats.
   Compute the exact fraction with equal-deployment loss at most the
   observed loss for the mark-only check, with q fixed. Also compare
   joint starts and retreats, giving each minute its original deployment
   weight. Split mean observed advantage over rotations into a part
   from pairing the mark with the observed retreat and the remaining
   part from changing the probabilities. Check whether a rotation
   could beat history at all. Verify the decisive count independently.
2. Freeze every individual flag used by any A or B three-minute history
   across the entire sample, including across block boundaries. Use the
   tag and clock minute to join, then allow only offsets that keep all
   those flags in place. Check against the source row names. This is
   stricter than preserving just the most recent mark and the three-mark
   sum. Report the surviving count, tail and number of minutes whose
   value can still change. If no informative contrast remains, report
   the gap. A residual rotation is a score diagnostic and does not
   itself assign binary flags.
3. Repeat with each test deployment left out. Slide the hour boundaries
   through all 60 whole-minute origins as a sensitivity at fixed sample
   size. Report the range and the fraction meeting the original .05
   timing screen. No phase selection. A timing advantage that survives
   the strict comparison, each omission and every origin would counter
   the proposed fragility. Otherwise locate the dependence and keep
   the original negative forecast and insufficient-support verdict.

Use the [replay commands](README.md#feeding-buzzes-and-vertical-retreat)
and `python3 -I experiments/buzz_retreat_timing.py INPUT_DIR CASES.csv`.
All calculations condition on the scored opportunities. The alternative
offsets are sensitivity checks, with no assumption that a whale's hunting
state is exchangeable throughout the hour.

## Additional checks before reading movement at the decisions

The first count showed 100 of the 128 cue minutes in another history
and only the identity among 18,432 mark schedules at the original hour
boundary when every history flag is fixed. Check the weaker condition
that each history keeps the last flag and three-minute sum used by the
fit. Even allow other, unscored flags to change where those features
permit it. Count the original mark schedules compatible with this.
Compute an exact tail for the original residual rotation separately.
Also move marks consistently in **all** appearances of a minute as
cue or history and recompute both predictions with the original fit.
Compare the incremental gain of the actual schedule with this coherent
alternative and report the fraction beating history. This moves parts
of the conditioning history, so it addresses a different question.

Could a turn in B's last few seconds be hidden by its net minute change?
We know the minute outcomes. We inspected the [FFI report and Appendix B](https://www.ffi.no/en/publications-archive/the-3s3-experiment-data-report-using-operational-naval-sonars-to-study-the-effects-of-continuous-active-sonar-and-source-proximity-on-sperm-whales)
legend, panel coverage, axes and example plots, and read
[@lazarevtill's #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
before this extension. No decision-level plot joins yet. Follow that
work's 3 m in 15 s scale and timing checks. Use whole-record black pressure
curves on Appendix B pages 182, 195, 218, 230, 298, 311 and 331
(241a/b, 244a/245a, 255b/c and 259b). No 259a panel identified.
Use UTC grid lines, no fitted lag or alignment to the outcome. Validate
against all S160W minute starts on each wearer within the panel with
a nearest vertex within 3 s. Require ≥30 matches, median absolute
error ≤5 m and 90th percentile ≤15 m. Check the partner's depths as
a decoy. Abstain on ambiguous or failed alignments.

On the original decisions take B's last plotted depth at or before
t−15 s and t with ≤6.1 s gaps including the edges. Count B as already
moving in the forecast direction if its signed change is ≥3 m. Use only
the recorded past for that flag. Report 10 m retreats by start and
early motion, missing coverage, and the original loss comparison on
the same covered minutes without this early motion. No refit or new
forecast. Report what the uncovered positives could change. Check
clock shifts ±3 s, a 5 m threshold and agreement with a separate
extraction or the enlarged panels. Give individual counterexamples
and group counts. The plot is a reconstruction of an already used
sensor. Earlier outward travel could itself follow the cue. This
cannot date a reaction or test reception.

## After the failed whole-panel coverage check

The whole panels matched their wearers, but **0/128** forecasts have
the required density. The traces have gaps of up to 15–18 s. The first
pass also inspected the nine baseline detail panels and their 49 covered
decisions, including five retreats. The internal grid sanity check
initially stopped on p. 218 (1.07 s deviation from the endpoint line).
Allow 2 s grid rounding, keeping the validation rules and the same UTC
conversion. No lag adjustment.

Two exploratory checks, keeping both failures and missing cases visible.
Use all enlarged panels spanning decisions, adding 187/190/193, 200/203/206,
225/228, 235/238, 303 and 316 to 184, 197, 220/222, 232, 300, 313
and 333/335. The added panels' titles and axes have been inspected,
without joining these panels to forecasts. Take the first qualifying
page in PDF order. Keep the exact original motion and validation rules
including the 6.1 s gaps, source baseline mask and fixed cases. Then
use whole panels separately for a **net change** sensitivity. Keep
the 6.1 s endpoint tolerances and drop the internal spacing condition
only. This gives 49 candidate windows before checking the changes.
Compare classifications on the intersection. No pooling into a new
sample. These estimates cannot establish continuous motion. Check
classification stability over both clock shifts and the higher cutoff,
and report loss on the subset as a descriptive comparison only.

After inspecting these checks, tabulate the overlap with the original
mixed timing strata. Bound the saving after exclusion of early motion
if any subset of the 43 unknown windows could still qualify. These are
post hoc coverage diagnostics on the same scores.
