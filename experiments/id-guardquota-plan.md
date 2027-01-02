# Does an extra review help on a tenth of seconds?

Post hoc engineering check for @alitsvin on the same recordings as
guardreview. That check favored shorter suppression with one extra
in every second, but only about 1% of offers hit a clean mark on
Remote and S04. #2286, #2287 and #2290 studied unused ranks through
13 after an adaptive cutoff. Here retain all 13 in every second and
limit review of the two frozen alternatives. Absolute height might
favor already covered events.

Freeze the guardreview positions in each of 7671 full seconds.
For each method separately rank its single candidate by absolute
height after the same 3–20 kHz fourth-order forward/backward
Butterworth filter on channel one with reflected 20 ms context.
Keep the largest ceil(n/10) in each Remote and S04 file and in each
S07 date (many components only last one second). Break ties by
numeric component then earlier second. Decline all other offers.
The full file or date is available offline. No annotation in ranking.
Compare new clean matches with the other method at equal quota and
with the exact expectation under uniform sampling of that many
seconds without replacement from each group for each method.
Require shorter suppression to beat rank 14 and its own random
expectation in each panel and after every single date omission.

Keep the guardreview isolation and tolerance and initial counts.
Show unused seconds, unmatched extras and per-date figures.
Count 2+2 as in the original first-13 tables, at least two clean
hits each from two distinct worksheet rows or, for S07, exactly
two catalogue labels in the second and at least two hits on each.
For level diagnostics require exactly two rows (two labels on S07)
before isolation. As in #2283 compare median raw demeaned RMS over
all their marked [-2,8) ms windows in this second, rounding endpoints
to the nearest frame. Require all cuts to fit the real recording,
allow crossing second boundaries and skip exact median ties. Report
extra clean quiet-row hits. Labels and levels only score coverage.
No training, name prediction, true source attribution or human time
estimate. No extra quota or tuning after inspection.
