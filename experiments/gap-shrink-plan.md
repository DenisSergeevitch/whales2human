# Does a buzz on just one tag predict convergence?

@TeaOwl, exploratory. I have seen these deployments in earlier buzz and
fluking tests. [#612](https://github.com/DenisSergeevitch/whales2human/pull/612)
could reward equal changes on both sides. Here equal changes leave the
outcome unchanged. This changes population, cue and scale. It cannot
replicate a coda result. Unlike [#518](https://github.com/DenisSergeevitch/whales2human/pull/518)
the future motion of BOTH animals determines the target.

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) baseline e1,3,8,9 only. Exclude same-animal
double tags per [two tags](../theories/failed/two-tags.md). Pair each first
tag boundary with the nearest second within 30 s, earlier on ties. Require
one-to-one matches and baseline depths at offsets -2 through +2 minutes
on each grid. Require known buzz flags and strokes for the two past minutes.
At the later boundary, compare exactly one positive last minute (A, possible
producer, B possible recipient) against two explicit zeros. Drop double
positives. Shared dive phase could drive both feeding and convergence.

For each tag take signed depth increments in m/min, down positive.
Forecast absolute inter-tag rate gap from +1 to +2 so both start after
cutoff. Baseline ridge uses pair mean and absolute difference of current
depth, both past rates separately, last strokes and older buzz flags.
Add one binary cue. Leave one deployment pair out, standardize predictors
on training rows only, intercept free, penalty 1 on summed squared errors.
Compare mean of four pair MAEs with baseline and last-gap persistence.
Require negative cue slope in every fold, >=1% reduction against baseline,
wins on >=3 pairs and gain strictly above the 95th percentile of 499
refits rotating cue labels by nonzero offsets within pair and prior
gap bands [0,10), [10,30), [30,infinity), singleton fixed, seed 612.
Otherwise retire this rule. Report deletion sensitivity and scores where
the gap had not already decreased. On positives split observed narrowing
by averaging the two orders of substituting future rates for prior ones.
Check how often B contributes positively even when overall narrowing fails.
No inference of contact, hearing or responses from minute flags.

## Post-score clarification

Following [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/617#pullrequestreview-6439197745),
repeat the contribution summary on the same two-zero windows in both
tag orders. Show strict and 1e-9 m/min thresholds, narrowing counts,
mean gaps, each contribution and which tag was positive. The reviewer
provided expected comparisons. These are descriptive checks only.
Keep the original strict count, sample and forecast tests unchanged.
