# Does calibrating the maximum on more clicks explain weaker rejection?

Exploratory T-2538 sensitivity audit by @alitsvin with Codex. The known
[transfer replay](https://github.com/alitsvin/whales2human/blob/3eeb18e3207509d24fd8c251098d7b6e8e9280b0/experiments/id-bandnull-transfer.md)
rejected 44.21% of issued sums, losing 7.59% of correct isolated
offers. [Audiorank](id-audiorank.md) studied gallery calibration ranks.
Here isolate the number of observations setting the local residual
maximum. Changing only that maximum can reject more mixtures but
also more isolated donors. Template separation and local path
conditions could account for differences between pairs. No global
cutoff, biological label, behavioral forecast or independent day.

Use the 45 fixed disjoint W/O pairs of 3eeb18e32. Reproduce
[transfer](id-bandcopy-residual.md) inputs and decisions with the
original 25 gain and offset settings. Keep all 1,806 folds having
both donors withheld, ≥3 calibration clicks per row and >4 µs
absolute difference of remaining median delays. Keep original
M1 templates, winner, eligibility, peak, residual score and previous
holds fixed. Compare the full local maximum with uniform independent
samples without replacement of **three W and three O** training
clicks, the largest balanced per-row size guaranteed by the original
four-click screen. Apply a single subset per fold to its 25 settings
and both solos. Average exactly over all subsets, without simulation.

For an issued score s, rejection means all six training residuals
are strictly below s. In each row take choose(number below s,3)
divided by choose(row size,3), then multiply the two fractions.
For the expected cutoff, difference this maximum distribution at
successive distinct training residuals, keeping duplicates. Check by
a second enumeration of the two rows' triple maxima. Verify the
original local maximum and decisions by pair and panel.

Report full versus expected veto counts for issued mixtures, correct
and wrong solo answers. Use original and both-solos-correct panels,
conditional losses within pair then equal pairs within episode then
equal episodes. Show each omission. Separately average calibration
maximum and absolute template delay gap across eligible folds within
pair. Describe Spearman correlations across equally weighted pairs
between training count, delay gap, each cutoff and mixture/solo losses
and the mixture minus correct-solo rejection contrast, overall and
under each episode omission. No significance claims. A positive
change in this contrast across all omissions on both panels supports
a consistent net gain. Even then the sample-size manipulation cannot
isolate the cause of the original cross-recording difference.
