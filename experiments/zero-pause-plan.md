# Do other-tag click rates help predict a documented return to search?

@TeaOwl, exploratory. #153 reports all 91 short test pauses as
zeros on its original clocks. Its author owns the clock correction.
#299 found empty RC marks and intervals outside train bounds. I
know those tables and many other scores on these encounters.
I have not joined these two releases to score search resumption.
The following is a separate endpoint audit and forecast, without
the fitted model, exposure windows or case list in #153.

## Prediction and observations

Use S101B btab for two 2017 tag pairs (182a/b and 186a/b).
Use S101C origins 60953, 62236, 61431, 83338 seconds from midnight
and S101T bounds [62236,108052) and [83333,128792). Milliseconds.
All phases. At B's marked buzz end predict an annotated regular
train starting in [0,2) s relative to the end on the same tag.
Match to the MaskingIndicators CSV from #299 on tag, elapsed onset
and duration. Require a unique BUZZ mark. Use the next positive
duration mark starting at or after the end, untied and inside
coverage. Abstain for intervening overlaps or missing follow-up.
A regular train qualifies with at least five detections and at
most 5 Hz as in the source paper. If that next mark is another
buzz or fails the detector screen, keep the outcome unresolved.
A late positive-duration qualifying RC is a negative on the
annotated endpoint only. Never infer actual silence.

On all 15 shared tags separately compare S101B pausedurl below
two seconds with this rule. Count exact zero vs other short vs
long, missing, disagreement and unresolved outcomes. Show whether
a zero length RC at the endpoint coincides with a zero pause.
No claim of independent annotation. These releases share teams.

## Forecast before reading the join

B must start inside the window with two seconds of coverage after
its end. Take B's previous buzz and A's latest buzz ending 30 to
600 seconds before B onset and its immediate predecessor. Require
all histories inside coverage, consecutive same-tag gaps positive
and at most 600 s, both B pauses observed and nonnegative and
previous B pause complete before B starts. Require finite depths
and positive rates, with no A/B pair matching both edges within
one second. No alternative if a field is missing.

Predict .75 for a short previous B pause and .25 otherwise.
Shrink halfway toward .5 if B changed mean depth by over 100 m
since its previous buzz. Push .05 toward one on a rise in A peak
rate, toward zero on a fall, no change on ties. Test the same
forecasts on the short-pause proxy and the joined endpoint.
Compare Brier loss against B alone and always adding .05. Average
per trial within date. No fitting. Rotate the signs through all
nonzero offsets within each B tag among scored cases. Reuse
singleton signs. Check whether B peak rate had already moved in
A's direction, remove these cases, retain first use per donor
and drop each occupied ten-minute block from joint start.

Require 20 resolved cases with both labels on each date. A loss
or tie against B on any adequate date retires the rule. A lead
requires lower loss than every control on both dates, surviving
deletions and guards. Also bound the possible Brier saving on all
eligible trials by assigning every unresolved outcome in turn
the most and least favorable binary label for its fixed update.
Require positive lower bounds for a robust lead. Otherwise
inconclusive. Shared dive state, detector sensitivity and prey
may affect the cue and whether search is marked.

Use python -I experiments/zero_pause.py ../sheet.zip ../search.csv
--rows. Report source IDs, omissions, forecasts, outcomes, date
scores and individual counterexamples. Independently verify the
linkage and gains.

## After linking the two releases

Among 1,176 zeros we saw 313 early and 67 late qualified returns.
All 67 late cases have a zero-width RC mark exactly at the end.
After the original 26 and 70 resolved trials lost .007404 and
.012893 in Brier score, test the measurement explanation directly.

Check whether all zero-width RC rows touching the 67 cases have
zero detections. Require that no positive-duration RC begins at
the same instant and report the minimum and maximum delay to the
linked train. Compare against zeros with no empty mark at the
boundary, by tag. Count delayed examples still beyond two seconds
with .2 s extra allowance. Do not infer actual absence of clicks.

For sensitivity, drop any paired trial with an empty RC at either
B endpoint (previous or target) and repeat the same comparison.
Also retain the original target filter but require the preceding
B short/long history label to agree with a qualified return on
that previous mark. Report sample sizes and unresolved cases.
No changes to the primary rule or thresholds.
