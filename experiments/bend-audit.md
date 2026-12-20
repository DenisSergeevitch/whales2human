# T-39 implementation notes before scoring

The [plan](bend-plan.md) stands. The source schema needs a few conventions.
Before scoring I saw that one development annotation had 54 clicks but
only 40 gap columns exist, and some rows have zeros or microsecond gaps.
Use the known time sequence up to the first missing or nonpositive gap
for competing marks. A bad tail cannot erase a usable prefix. No future
length, overlap flag or class enters a forecast. Count other starts in
[onset − 10 s, onset), isolation in [onset − 1 s, t]. Apply the five-second
exclusion through the endpoint after coverage checks. Use population
standard deviations, raw pressure difference divided by five for speed
and the 5 s angle ending at t for the quiet check.

I also saw discrepancies with the [S01](../SOURCES.md#s01-dominica-dialogues)
development annotations when comparing on tag and onset. As a sensitivity
check report development error on the original predictions where exactly
one S01 mark at the same onset agrees on role and the first three gaps
(within 2 ms), with no same-day S01 match to those gaps on another tag.
S01 shares underlying records, so agreement cannot validate an identity.
No change to the primary rule or decision thresholds. Insufficient coverage
(fewer than four development dates or ten transfer events) takes precedence
over a negative verdict.

## After development, before transfer

The independent implementation finished first. Both gave 633 windows
and 4.410311° baseline versus 4.321174° with the cue. A small reduction,
but the fitted coefficient was negative in every fold. Keep the primary
rule frozen. One rival deserves a separate diagnostic. Acceleration is a
ratio of parts of the very duration we adjust for. A linear term in log
duration may leave curvature that the ratio can capture. Add only squared
log duration to both models (before standardizing, same penalty), then
check if the gain survives. Show development and the same reserved date
alongside the primary result. No new threshold, no substitution or
selection between models. Both analyses spend that date.

## After transfer, exploratory diagnostic only

The transfer gain was +0.031043° and the refitted shift gained +0.027302°.
The maximum transfer ratio was below the development median. The augmented
model raised 46 forecasts and tied three. Did it need the particular
call at all? Hold the original fitted model fixed and circularly shift
only the evaluation ratios through every nonzero offset on each date.
Report how many offsets match or beat the real timing and the mean
error over offsets. This preserves the range and sequence of ratios but
can cross bouts and breaks their relationship to duration. It diagnoses
sensitivity to alignment, cannot establish exchangeability and does
not change the planned verdict. No refit on the reserved date.

## Review check on the spent 2016 date

This is exploratory. We have already seen all outcomes, the fixed-ratio
and deletion checks [reported in review](https://github.com/DenisSergeevitch/whales2human/pull/39#issuecomment-7893728792)
and rotations within recordings. [T-366](https://github.com/DenisSergeevitch/whales2human/pull/366)
uses this date for speaker order. Here the outcome remains the wearer's
five-second turn. A recording-wide rhythm could explain the apparent
gain even if the particular call adds nothing.

Keep the trained models and all 49 transfer contexts fixed. Reproduce
the constant ratio of one and remove each S19A REC segment in turn
without refitting. For the new comparison, substitute each other scored
ratio in the same REC whose first-to-fourth duration is within a factor
of 1.10 of the target's. This limits duration mismatch without requiring
identical timestamps. Average absolute errors over substitutes for each
target, then over targets with a match. Compare the baseline and actual
ratio on just those targets. Report unmatched windows and the number of
segments represented. If substitutes do as well, the exact pairing has
no advantage in this subset. A smaller actual error would still need
independent dates. Substitutes can come later in the recording and share
activity. This offline control cannot serve as a live forecast. Keep
the original verdict and thresholds.

After scoring, we split the original errors by match availability to
locate the overall gain. We also dropped each matched segment in turn,
keeping the same substitutes for the remaining segments. A separate
calculation used rational durations from the CSV, unordered pairs and
augmented least squares on the independent recount. It recovered all
104 pairs and the three matched errors to six decimals.
