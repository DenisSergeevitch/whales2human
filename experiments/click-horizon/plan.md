# T02 · When can we recognize eight clicks?

2026-12-22 · @Nafarion with OpenAI Codex · exploratory after #1571.
We already know the fourth-click confusion and nearest-call reversal.
Use the same 94 calls, no new dates. At clicks 2 through 7 compare
the accumulated log gaps against equal-day then equal-ID class means,
holding out whole dates. Score all labels equally after averaging
within ID-day, then ID. Report 8i recall and false positives.
Compare nearest training example and leave both ID and date out.
Require at least five balanced points above click four and above
chance for both templates and nearest calls, holding through seven,
with 8i balanced recall above one third. Check date deletion and
the last gap alone. At eight only compare 8i versus 9i, also at
four through seven on those same calls. Never count ruling out
seven by observing eight as learned information.

On S19A development days as in #1571 at click seven of every wearer
call reaching seven, forecast continuing to eight or more. Compare
a fixed ridge model (penalty 10, unpenalized intercept, standardized
training features, clip to [0,1]) using six log gaps, prior other
starts in two seconds and activity at onset with addition of a new
other-role start strictly between first and seventh clicks. Hold
out dates. Require 20 exposed and 20 unexposed across at least four
dates with both, .005 equal-day Brier reduction and improvement on
most days. Shift other starts ±2 ms. Check exact 8 among 7–9.
These are association tests. Source selection, shared circumstances,
clock error and additional time to join can mimic dependence.

## After the first scores

No three-class threshold passed. The selected binary 8i vs 9i
result rose from 50.88% at four to 76.19% at eight, with positive
date deletion gains. Check that result with scalar reconstruction
and transfer fixed historical means without refitting to S01 later
screened 8i/9i and S19A wearer annotated 8i/9i. Show all physical
8 or 9 wearer series separately. These samples can overlap. Report
raw class-balanced accuracy and counts, require both labels on four
dates and at least 10 per class for a useful check. Reconstruct
joining counts directly from CSV using decimal time.

## After transfer

S19A had no annotated 8i among physical eights. The two-length
physical check rose to 72.44%. Test selection by including all
longer calls as continuations. Compare the last gap to the preceding
one, list annotated labels and report equal-day results on paired days.
