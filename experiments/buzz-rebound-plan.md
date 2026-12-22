# Does one whale's drop and recovery predict another's?

@alex-karo with OpenAI Codex · 2026-12-21 · exploratory extension of
[T02](../theories/current/shared-rhythm.md) and
[T-119](../theories/failed/buzz-peaks.md). I read earlier results and
code, including the clock correction and the reports in
[#153](https://github.com/DenisSergeevitch/whales2human/pull/153),
[#190](https://github.com/DenisSergeevitch/whales2human/pull/190),
[#234](https://github.com/DenisSergeevitch/whales2human/pull/234) and
[#280](https://github.com/DenisSergeevitch/whales2human/pull/280),
and checked Table 2. These recordings are spent. I have yet to examine
the source rows or score this rule. A count of peaks can include falls
with no rise. A threshold for a return to fast clicks can miss small
recoveries. Test the size of an actual fall followed by a rise.

## Freeze before scoring

At the marked start of a feeding buzz on wearer B, predict the size
of the largest recovery in the first four seconds. Use the first eight
consecutive full half-second rates in Hz from the start. At each inner
bin take the smaller of the drop from the highest earlier rate and the
rise to the highest later rate. Take the maximum of these values and
zero. This gives zero for any monotone series. Use this same measure
on B's immediate previous buzz P and on another wearer's buzz A.
The forecast assumes knowledge of the start, conditional on later
audit and coverage. No B target bin can enter the prediction.

Use [S101B](../SOURCES.md#s101b-buzz-tables), both CSVs in Data Sheet 1
with the ledger hash. Use the corrected recording origins from #119 and
joint windows from [#236](../theories/failed/mid-buzz.md). Develop on
199a/b/c (18 July 2005). Score once on each of 182a/b and 186a/b
(1 and 5 July 2017) with both directions and midnight crossings together.
Keep P ending in (0,600] s before B. Select the most recent other
wearer's end 30–600 s earlier. Reject ties, incomplete inputs, P or A
outside the joint window and missing four-second B follow-up.
No substitution. Use the teams' wearer assignments. Check nearly
coincident marks, clock shifts of ±10 s for A and both earlier quality
flags. A 30 s buffer cannot establish arrival, separate echoes or show
hearing. No inference of silence.

Shared prey and depth could give both whales a wide range of rates.
Does their order add anything? Keep the first and last A rates fixed
and average recovery over all permutations of the six inner bins.
Add one quarter of actual minus average A recovery to the context
forecast. Expect greater recovery on B after excess recovery on A.
Keep signed forecasts for squared error. Give the context forecast
P recovery, duration, peak rate, mean depth, vertical speed, activity
(ODBA) and age since end. Add the same for A with the permutation
mean in place of recovery, plus the absolute depth difference.
Use the mean B outcome among the 20 closest 2005 cases by squared
distance after scaling each feature by its training standard deviation.
Ignore constants and break ties by B key. Omit self in development
diagnostics. Also score P features alone and repeating P recovery.

Average squared Hz errors within recipient, then equally by recipient
on each date. Require at least 20 forecasts, 10 distinct A marks and
variation in cue and outcome per test date or call it inconclusive.
Fail the rule if either supported date saves less than 2% over context
or fails to beat P history. For a candidate require both dates to pass,
positive gain after dropping each A and under either clock shift, and
at most 5% of rotations as good on each date. Otherwise inconclusive
if the primary score passes. Rotate the ordered excesses across distinct
A marks within tag, keeping all uses together. Enumerate both tags'
shifts jointly including zero. Report date and wearer scores, first
use per A and P ending before A starts to test repeated evidence and
a response already in progress. These checks cannot prove independence.

Run python3 -I experiments/buzz_rebound.py DATA.zip for development,
add --test for both pairs and --details for keys, exclusions, forecasts,
outcomes and individual errors. Count every marked B once. Cross-check
selection and scores separately. Record changes before scoring. Seek
paired audio with measured arrival times for any independent test.

## T-440 · before the first score

[Draft #440](https://github.com/DenisSergeevitch/whales2human/pull/440).
The initial 199a rows show a 110 ms fragment before full bins.
Use the first full bin starting in [0,500) ms from the audited start
and require seven more with no gap. Thus four seconds of full bins
can end just before 4.5 s. Report exact start alignment too.
Keep all eight bins inside the audit and joint window. Round times to
milliseconds. For the forecast use summary quality only in a check.
Report near copies (starts and ends both within 1 s on different tags).
For timing sensitivity move A alone, including its window check.

## After 2005, before 2017

At 24387ae7 the development check had 225 cases, 103 A marks.
Squared error rose from 1.151874 to 15.548386 Hz² (209 worse, 16 better).
All B openings began with a partial bin or delay. None of the eight-bin
runs began exactly at onset. Shuffling can introduce large artificial
dips. The quarter step may overshoot and predict negative sizes.

Keep the test unchanged. Add a floor at zero as a diagnostic and
count negative forecasts. Also give each wearer its own best constant
correction to context in hindsight. Center cue and residual within
wearer. For each date compute the maximum possible further saving
from any nonnegative common slope on the centered cue by least squares.
Repeat with raw A recovery in place of excess to check the choice
of shuffle. These are sample bounds on additive rules with no clipping.
No test outcome enters any real forecast. Check the original score
without windows from P, A or B through follow-up that touch the
experimental runs in #119.

## After both test scores

At dff5d497 error rose from 46.006106 to 79.736139 on July 1
and from 13.766179 to 30.034525 on July 5. Even the zero floor lost.
The raw slope bound differed between dates. The largest two targets
on July 1 were 44 and 34 Hz. Test dependence on a single A mark for
both bounds. Also check a simpler update with no negative predictions.
Move context one quarter toward A's observed recovery and compare
with the same move toward zero and rotations of A. Check both this
update and the original on the same eligible cases with seven bins
on all three marks, so every target bin ends within four seconds.
Rebuild all features and training outcomes for that check. These
are post hoc checks on spent dates. Keep the verdict.

## Clock correction after the independent check

The separate clock calculation put 199a_59 at 55,270.9 s and chose
199b_30. At ecc4fefe it was at 55,370.9 s and excluded. I typed
40,047 for 11:05:47 UTC instead of 39,947 (47,147 minus 7,200 in
#236). Replace all origins by clock strings from #119, check each
against #236 and rerun selection, training and every score. No change
to the rule. All dates remain spent. Superseded direct errors were
44.947405 and 14.632583, seven-bin context to original update
45.798438 to 69.920924 and 9.761786 to 23.258862. The earlier commits
retain all scoring versions.

## After correction

At ca51e156 the planned update still lost (45.757420 to 79.724483
and 13.669274 to 30.007041). The direct alternative helped only
on July 1. Independent checks identified four uses of 182b_27
and a zero detection bin in both that mark and the largest target.
Show direct error after deleting each A and after deleting each B.
As an outcome-selected diagnostic remove cases with a zero bin on
any of the three openings. Do not retrain or treat that as a forecast.
Show direct error on fine-filtered P and A too.

## After review of the 30 s buffer

[@vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/440#issuecomment-7899422409)
identified two July 5 cases where A's eighth bin might reach B too late.
This is a post hoc sensitivity check. I saw the exclusions and checked
the scores locally before adding the replay. Keep the original samples,
training and forecasts from 87258eec. Use S299R only to check timing
after prediction. Omit cases separately for the end of A's eighth
complete bin and the end of A's entire buzz. Use modeled positions
at both starts, a 6,371 km sphere and 1.50 km/s. Check 1.40 and
1.55 km/s too. Recompute the same recipient-weighted errors on each
subset. Do not select a replacement buzz. Report B's actual window
relative to onset, including the offset to its first complete bin.
