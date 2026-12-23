# Do two whales change their opening search interval together?

@TeaOwl, exploratory. I have seen the MaskingIndicators headers,
label counts and clock offsets, the paper and earlier Norwegian
results on these two dates. No paired first-interval scores seen.
#292 forecasts a buzz from a change within one train. #216 predicts
time spent clicking. Here both cue and target are the first gap
between two regular clicks. Shared depth and exposure could affect
both animals.

Use Isojunno et al. Supplement_data.csv at e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a.
Use audited regular trains (RC) from both wearers on July 1 and 5,
2017, one trial per B start. At B's first click predict ICI_first
in seconds. Retrospective selection of regular trains only.
Use recording origins 60953, 62236, 61431 and 83338 seconds from
midnight from #101, compare to GMTtime. Use S101T joint windows
62236 to 108052 and 83333 to 128792. Round times to milliseconds.

For each B start require three last completed B regular trains and
the latest completed A regular train with its three predecessors.
Use within-window trains only. A must have finished at least 5 s
and at most 120 s earlier. Use no substitutes for missing fields.
Require all seven history starts within 10 minutes of the decision.
Require finite depth_first and positive ICI_first above .22 s on
histories. For A's latest train require positive duration and
ClickN/duration below 5 Hz. Score positive finite B first gaps
ending within coverage, without screening on eventual target rate.

Forecast the median of three B first gaps plus a context adjustment.
Take one quarter of the difference in B first gap between the
history nearest B onset depth and the median (prefer latest tie).
Add one quarter of A's most recent first gap minus one quarter of
its corresponding three-train depth-adjusted forecast, floor at zero.
Compare absolute error with context alone, plain B median, B's last
gap and the opposite update. Compare also with mean error of every
nonzero cyclic shift of donor residuals within ordered tag pair in
time order, retaining all B histories. No training or date pooling.

Require at least 20 forecasts on each date. Higher or equal error
versus context on any adequate date retires the update. Otherwise
call insufficient coverage inconclusive. A lead requires improvement
over all alternatives on both dates, stable when removing any
one ten-minute block from joint start, using each donor once,
moving A clocks +/-2 s, excluding target gaps <=.22 or overall
detections >=5 Hz, retaining only B starts within 100 m depth of
the donor start, and excluding B where its last gap already changed
in the proposed direction relative to its penultimate one.
Report exclusions, individual errors and reuse. Recount with a
separate implementation. Run python -I experiments/first_gap.py
../Supplement_data.csv --rows. Expect recording counts, trial
locators, date errors, shift comparisons and deletion ranges.

## Input check before any forecasts

The first run stopped at the no-overlap assertion. In four tags
43 RC rows round to zero duration with zero detections and no
interval. Drop these empty rows. Eleven repeated positive-duration
rows share tag, start, duration, depth, first gap and count with a
previous row. Collapse each pair to its first CSV locator and
retain the overlap assertion. The next-label field can differ and
is never used. As a check abstain on any forecast touching a repeated
train as target or anywhere in its seven history records.

## After scoring the first-gap prediction

At 33 and 88 trials the update added .397 and 31.944 ms of error.
Seven targets report a gap longer than duration and ClickN = 1.
An interval cannot have both endpoints inside a shorter train.
Do not assume which field or boundary produced the discrepancy.

Before recounting, scan all 15 tags and all RC rows. Report raw
and distinct tag/start/duration/ClickN/ICI_first tuples, finite
positive gaps, reported count below two, gaps exceeding duration,
and excess over .2 s (allow .1 s at each edge as a check, not a
known precision). Show at least one locator. Separately require at
least two detections and a first gap no longer than duration for
the target alone and for all eight records. Show how many cases
actually rely on a recorded B or A history interval extending beyond
the decision if measured from its start. Preserve the primary
losses. This is a data consistency test, not a new direction search.

## Is the anomalous interval compatible with the preceding pause?

The scan found 401 raw overruns, all on records with fewer than
two detections. The largest is row 62461, whose 162.874 s gap is
close to the preceding 162.8 s pause. This suggested the following
diagnostic. It cannot identify exact click times.

Use the first locator for each distinct regular tuple above. Include
a positive first gap longer than duration, exactly one detection,
and adjacent regular trains with >=2 detections on both sides.
Order all marks on a tag by onset. Skip empty zero-length rows,
collapse duplicates, and reject overlapping neighbors or ties.
Compare the interval with start minus prior end and next start
minus end. A gap can span the adjacent boundary if it falls between
that pause and that pause plus both durations. Also check a simpler
proximity rule, absolute difference <=.2 s from the respective
pause. Report both, neither and direction counts. Repeat on the
two 2017 dates separately and the remaining tags. Timing geometry
alone cannot identify the producer or the detector convention.

## Published detector exclusions after the boundary audit

Reading the paper's exclusions (lines 226-228 and 273-275) shows
that one-detection cases could not enter the authors' regular
train analysis. Our raw-table inconsistency is a reuse warning.
Apply their count and rate limits (at least five and at most five
per second) to all eight records of existing forecasts, separately
from the two-detection containment check. Retain the original
strict donor rate. Report how many survive and both losses even
if below the original sample floor. No new candidate selection.
