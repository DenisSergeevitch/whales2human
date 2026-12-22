# T-392 · Implementation decisions

[First plan](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/392)

## After the notebook replay, before forecasting

I recovered 93/150 vs 1524/2985. I know that 61/150 flags lack even
one same-role, one-shorter start in the preceding ten seconds and that
two first changes on other roles have already begun by the last click.
[#115](https://github.com/DenisSergeevitch/whales2human/pull/115) also
reported the 48 first changes on the same role. [#134](https://github.com/DenisSergeevitch/whales2human/pull/134)
checked another set of timing cases. No outcome of the new forecast
was used to choose these details.

* Order marks within REC. Before A use 10 s of annotated history,
  including any role. A previous prompt return means a B start in
  [previous A, previous A + 2 s). The target is a **new** B start
  before A + 2 s versus at or after 2 through 10 s, conditional on
  a mark. Never substitute another B for an excluded one. A new
  start by A or B during the wait, including simultaneous starts,
  voids the decision. Include the nth mark by 1.35 s, count any
  further A mark through the deadline. Reject a cue if any mark of
  another series is within 2 ms of any of its observed clicks. Lock
  once eligible, ending on the return or timeout even if the outcome
  is later withheld for doubtful credit.
* Use ticks of 0.1 microsecond for arithmetic, rounding S19A.
  [T-37](../entry_motion.py) views, [T02](../recipient_pace.py)
  release buffers. Trailing half-second medians at 1 and 6 s before
  A onset, using the file rate. Take pressure depth and pitch at the
  later window and their differences. Use the log RMS of successive
  3-axis acceleration changes over those five seconds. Also use B
  count, time since latest B start, last B interval (10 s for
  missing), indicator of only one B, and previous prompt status.
  Add other-role count, count by A, age and click count of the
  reference, first and last gap through n, span to n and its
  difference from the previous span. The B benchmark knows status
  and time left as well, so it has the same exposure window.
* One unweighted fit per training fold, zero out constant columns.
  Give each scored date equal weight. Loss is conditional on a
  marked return. Count both signs and report all decisions. Hold
  predictions fixed for 10,000 whole-date bootstrap draws and cue
  rotations in time order including zero, independent by REC and A
  role. Check the derivative of mean saving at weight zero. Use
  refits for dropping a development date. No selection on later data.
* Check stricter eligibility without changing the model. Require
  a marked B return between the reference and the current A, check
  role and click agreement in S19A, and check a gap of ≥100 ms
  from decision to return. Separately count B starts before the nth
  mark and during the 400 ms wait. Quantify if B's prior coda
  continued through decision. Recheck the label audit allowing
  references to any role or using a gap between codas instead of
  onset distance. Show what survives in the single selected marks
  per date. These are sensitivity analyses.

## Preflight, before any forecast scores

The first run stopped on S19A row 110. Its tenth reported gap was
nonpositive. A second check assuming enough columns stopped at ICI41.
The complete screen found 14 rows with a nonpositive or unavailable
gap and 157 on 133b without a focal flag. All are in the alternative
annotation used for a sensitivity check. None is on 103a. Treat them
as unable to corroborate a source. Keep a hard error in the forecasting
inputs and leave S01 selection and all scoring rules unchanged.

## After development, before applying the fixed rule to spent dates

[The fixed implementation](https://github.com/9yocat-rgb/whales2human/blob/12ba3d5ca19bb586482fecfef42d32370cb90f44/experiments/extra-click/score.py)
gave 207 scores on seven dates, 13 extensions, 69 flips and
+0.032204 nats against context. The 99/999 rotations at least that
good and the loss of 0.024579 after removing 061b already prevent
a candidate. This is inconclusive under the [original rule](plan.md).
Keep the same inputs, clock, predictions, splits and decision criteria.

119b has just two scores. Most of the gain comes from S01 row 3514.
A mark 6.95 s after its fifth click differs between annotations.
The decision saw five on both. The return is just 44.7 ms inside 2 s.
Three development dates have no extensions, so a change in calibration
alone can improve their score. These observations motivate the following
exploratory development checks. They cannot rescue the forecast.

* Compare the update against pretending there is never an extension
  while retaining the same subtraction of q. Also rotate actual extensions
  within REC and role, leaving each history probability q in place.
  Show supported groups, the effect of deleting 3514 with fixed predictions,
  and dropping all returns within 100 ms of the 2 s boundary.
* Count extensions that look like adding just one click to a repeated
  rhythm. At decision require exactly n+1 and every first n−1 interval
  within 20% of its reference duration. This illustrative tolerance
  allows modest tempo drift. Count the overlap with retrospective flags.
* Challenge source and timing. Require S19A agreement at the decision
  on the cue, at onset on the reference, and in full for marked B calls.
  Look for cross-tag support for 119b and competing marks or regrouped
  series in both early examples. Check that masking all later marks
  leaves the live decisions unchanged. Verify key rows from the CSVs
  and check the fits by a different calculation.

Use the spent recordings only to replay the frozen forecast, with no
further tuning or additional search for predictors.

## After the later replay and independent recount

The fixed later S01 gain is −0.075879 across five scoring dates.
133b has no score. The separate 103a gain is −0.014208. A second
implementation recovered all 232 decisions and 58 withholdings.
On development the full, same-REC S19A check retained 129/207
(+0.001571). The decision-prefix check retained 130 (+0.032379).
Omit 3514 alone and the original gain is +0.001396. Rotate actual
extensions with q fixed and 316/999 shifts match or beat the gain.
Only one extension adds exactly one click with all previous intervals
within 20% at decision.

**Recording-name sensitivity.** S01 row 618 also occurs at the same
time in S19A row 612 under `sw061b00` instead of `sw061b003`.
Check development again changing only REC to deployment in the prefix
agreement test. Require a unique same-role start and matching gaps to
0.1 ms as before. Report the full-coda version too. This is a second
annotation check only. Never pool recordings for forecasting.
For the two selected flags with a prior reference and a subsequent
first change on the wearer, give both earlier and later B delays.
I have inspected those cases. Check directly that censoring the input
at the decision leaves each selected forecast unchanged.

## After resolving the label mismatch

Matching the same local role on the same tag without requiring identical
REC strings retains 191 prefixes (+0.032196) or 190 full sequences
(+0.001388). The strict checks stand. Erasing all observations after the
decision changed no live decision.

**Two-tag check on development.** Row 3514 has an apparent counterpart
on 119a. I have seen its timing and local labels. Check all development
trials for that level of support, without refitting. On a second tag
on the same date, require both A series credited to its wearer and
the B return to a non-wearer. Match every A interval through its
reference or decision cutoff, and all gaps of the B return (equal
count, at least three clicks), to 2 ms. Require three distinct rows
in the same REC in order. Admit a unique triple with start offsets
spanning ≤10 ms across the three series. This is a local clock
consistency check. Compare with moving the B offset alone by ±1 through
±5 whole seconds. Do not select or align on favorable outcomes.

The two May 2018 [S04](../../SOURCES.md#s04-may-recordings) dates
lack matching movement files in the S06 release. A binary non-wearer
label alone would also pool possible partners. Do not substitute those
data into this same-role, movement-adjusted forecast.
