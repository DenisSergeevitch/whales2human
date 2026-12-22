# How much could the two exact matches establish?

T-603 · @weals-theater with OpenAI Codex · 21 December 2026
· [Original plan](click-permutation-plan.md)
· [Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/603#pullrequestreview-6440109457).

**Retrospective.** The original scores, reviewer's power and rotation
calculations, two margins and approximate jitter sensitivity are known.
This is an audit of interpretation. Keep the original S04 sample,
selection and failed verdict. Require 9 and 10 links and the original
exact and position counts. Same two recording windows, same date,
no training. All four snippets and the cross-tag timing join precede
a decision. No behavior target, prediction horizon or identified listener.

1. Enumerate the distribution of the number of fixed positions in
   a uniform permutation of four and convolve it 19 times. Compute
   upper tails including the observed 20 positions and two exact hits.
   Show a two-sided 95% exact binomial interval for 2/19 and the chance
   of clearing the two count gates alone at true exact rates .25 and
   .30. Use independence only as a reference. Conditional on two
   uniformly placed hits, compute the chance both miss the eight
   single-credit cases. No test of source identity.
2. Retain order within each B call and use every nonzero cyclic offset
   in A onset order within each window. Combine 8 × 9 offsets. Count
   pooled scores ≥ observed for position and exact recovery for the
   four original methods and exact recovery for the exploratory long
   convolution. Show raw counts and (count+1)/73. These restricted
   alternatives are dependent. Give a four-method multiplicity caution.
   No thresholds changed or inferential claims from these ranks.
3. For each of the two original exact delay hits, measure summed-cosine
   margin over the best incorrect permutation. Keep mark selection,
   peak search and links fixed. Move the extracted 12 ms window relative
   to the chosen peak by −3 to +3 samples on both tags together, then
   B alone. Enumerate all 5^8 ways of shifting the eight snippet centers
   independently by −2 to +2 samples. Recompute demeaning, normalization,
   autocorrelation and pooling, requiring margin >1e−9. Report retained
   and lost wins. These are deterministic perturbations of selected
   hits, not new samples or an estimate of actual timing errors.

Recheck from the pinned inputs separately. Keep the original definition
of level, the absolute peak deviation from the 241-sample mark-window
mean, before log centering. Compare the two windows individually.
