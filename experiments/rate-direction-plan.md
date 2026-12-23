# Does a late concentration of clicks predict more heading variation?

@TeaOwl with Codex. Exploratory follow-up to #119, #234 and #101.
I know those paired samples, pitch and effort results and the peak
count problem. I checked S101B field definitions and example rows.
I have not scored this direction feature or heading forecast.
A late concentration might index sustained pursuit of evasive prey.
Shared depth, prey and movement already in progress could account
for a forecast even without reception.

Use Isojunno and Miller S101B Data Sheet 1 and Table 2. At a marked
B buzz onset predict square root of head_var over that buzz. Use
the corrected #119 selection and clocks unchanged (S101C, S95T,
S101T). Require immediate previous B buzz P ending >0 to 600 s
before onset, latest other tag A ending 30–600 s before onset,
#119 validity and class availability for all three and valid heading
variances in [0,1]. No substitutions. Retrospective inclusion.
No claim of hearing. Train on July 18 2005, test July 1 and 5 2017
separately keeping both directions and overnight periods together.

Within A's audited interval use full 0.5 s bins with finite nonnegative
click rates. Require ≥4 contiguous full bins spanning the full-bin
interior (less than 0.5 s uncovered at each end), no overlaps.
Use millisecond rounding. Let E and L be the first and last two-bin
mean rates, skip E+L=0. Signed contrast D=(L−E)/(L+E).

Ridge baseline predicts the heading target using #119 Case.x()
without final A peak count, plus square root heading variance of P
and A, smaller and larger of E and L and mean full-bin rate.
Standardize by training population SD (constant columns scaled by 1),
unpenalized intercept, sum of squares plus 20 times squared slopes.
Bound baseline to [.05,.95]. Add .025 D, compare to baseline, reversed
order (subtract .025 D) and repeating P heading measure by MSE.
Also report the exact range of positive coefficients through .05
beating baseline per date using the quadratic loss difference.
This is a feasibility check, no retuning.

Require ≥100 training and ≥30 test cases per date with ≥10 distinct
A cues each test date. Retire on any adequate test date tying or
losing to baseline or reversal if training is adequate. A lead needs
both dates adequate and ≥1% reduction over baseline on each, beating
repeat, positive gains in both directions, when weighting distinct
A cues equally, after removing #119 experimental runs and dropping
each occupied 30-minute B onset block. Also check all A full bins
fine-filtered, and the subset where A ended after P. Report overlaps
and individual misses. Require new encounters before promotion.
Independently rebuild key counts, direction and primary scores.

## After seeing the two losses and the reversal gains

An early diagnostic subtracted nonconsecutive ltab identifiers to count
bins. Replace this with actual group sizes and physical CSV line numbers.
No changes to retained trials or forecast scores.

Check whether the reverse improvement requires the correct order on
the correct cue. Preserve the magnitude and all context. Rotate signs
among distinct nonzero A contrasts on the same tag in onset order,
keeping every use of A together. Use every nonzero rotation separately
on each tag and all combinations within date. Count how many reversed
losses are at most the actual reverse loss, including ties. Also
compare to always adding the magnitude and always subtracting it.
Check the sign learned by adding D to the standardized ridge fit on
2005 only, keeping penalty and clipping. Show both test losses.

Require reverse beating both constant signs and fewer than 5% as good
rotations on both dates, with a negative fitted coefficient improving
both dates, to suggest an independent follow-up. No change to the
original verdict and no promotion from these recordings.
