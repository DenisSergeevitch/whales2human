# Does an unchanged instrument rotation transfer?

The [earlier calibration](id-landcal.md) was chosen after seeing
#3536 results. #2968 reports a change of AMAR384 orientation on
5 November 2019. #3139 window counts and the #3512 paired catalogue
results are known, but I have not examined the later #3139 group
predictions. A rotation fitted using other late dates can include
future information. A fixed early rotation and a strictly forward
refit answer whether matching could work before future links exist.

Use the same [early lists](id-landroster-plan.md) and [late
lists](id-landturn-plan.md). Fix one threshold from the ten smallest
substitute distances of the 102 early out-of-fold predictions, backing
off ties beyond ten. No late tuning. Test the first qualifying query
per file pair with the [existing fit and tie rules](id-landbeam-plan.md).
Purge shared test files. Report two rotations on exactly the same
late queries, separately by date and pooled.

1. Fit once on all early links without any later link.
2. Fit from scratch on **strictly previous late dates only**, including
   singleton training lists. Withhold on cold start or unsupported
   rotation. Include these holds in the denominator. Also report
   scores on common supported dates and the amount of training data.

Count correct issues, errors, abstentions and issues with the target
removed. Check angular change between each supported refit and the
early rotation using the trace of their relative rotation. A forward
refit should improve correct coverage over the fixed early fit without
exceeding 10% substitutes. Keep the 50% correct operational goal and
require 20 queries on five supported dates for an assessment. Otherwise
describe the gap only. These are associations to timing links on the
same detections. No ground truth for individuals or receiver behavior.
