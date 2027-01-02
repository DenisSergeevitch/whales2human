# Timing correction after review of #5807

2 January 2027, after the first results, before rescoring. The [original plan](PLAN.md) and its decision rule remain on record. These are sensitivity checks on the same calls, with outcomes already known.

The review identified a mismatch in step 3. If Y = a + bX, b > 0, the median of five Y−X delays is a + (b−1) median(X). Unequal spacing can move the mean of X far from this time. Also, the within-call fractional stretch uses the credited clock as denominator. For Y credited the target is 1000(1/b−1), not 1000(1−b).

* Keep all eligibility, neighbor searches, exclusions, groups, controls, weights and decision thresholds. Preserve the original output and allow replay with `--original` (mean X).
* Use the median of the first five marks on the credited clock for the reference denominator by default. Also run `--median-x` to isolate the review correction on the originally specified X axis. Keep the delay itself unchanged. The identity only holds for affine timing. Under noise, the median delay need not come from click three.
* Check the review's three X sequences in hundredths of seconds, (0,184,186,188,190), (210,212,214,216,218), (238,240,242,244,428), at Y = 3 + 1.001X in seconds. Recover the old failure and exact agreement after correction. Exercise both credits and both slope directions with valid gaps. Rebuild losses separately with decimal milliseconds. Compare the raw constant-delay fit and selected rows to the saved run.

No new test of a listener or independent replication.
