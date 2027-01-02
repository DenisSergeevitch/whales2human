# Does the link to duration need the two particular middle gaps?

2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
Exploratory, upstream `27f76feef04ff7e679d5665b2ddeef51d8503d30`.

For five-click Dominica calls labelled 1+1+3,
[@kviz781's #4862](https://github.com/DenisSergeevitch/whales2human/pull/4862)
found that a lower third-to-second gap ratio goes with longer duration
(mean within-date Spearman correlation −.3287). We share all these
recordings. [#4179](../../theories/current/s01-113-opening-vs-closing-elasticity.md)
found that the first two gaps together take a greater share in longer
calls. Perhaps the first **pair** stretches more than the last pair,
without requiring a particular order within either.

Test this by holding each actual duration and **all four gap lengths**
fixed. Randomly exchange gaps 1 and 2 and independently 3 and 4,
with probability 1/2 each for each call. I predict that at least half
the negative rank association remains in expectation, in the whole
sample and after dropping any single date. If the observed score is
nonnegative or the expected score is above half the observed negative
value in any of these, the prediction fails. “Half” asks if most of
the rank signal survives. No claim that the order is irrelevant or
that such permutations have equal probability in nature.

I saw the parent score, filters, subgroup summaries and
[recount](../coda-shape-table/census.csv), and have worked with the
catalogue. I have not computed the order comparisons. The
[gap elasticities](../../theories/current/cross-ocean-gap-elasticity.md),
[adjacent residuals](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md)
and [covariance contrast](../gap-contrast/README.md) motivate this
specific grouping. [#5052](../coda-shape-table/README.md) simulates
shared pace and neighboring variation. Here both actual two-gap spans
are fixed on every call. Checked current and failed work, source
warnings, concurrent PRs and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All analyses reuse published marks retrospectively. No holdout,
identifiable caller, listener, forecast or inference from silence.

## Cases and benchmark

* [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. and DSWP,
  `DominicaCodas.csv` at `7228c8eed2cc27ddd23b74c51aeccec9d762389e`,
  SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
  [T-3074](../../tools/coda-pairs.md) links in `tools/coda-pairs.csv`,
  SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
  Verify both before scoring.
* Use [#4862 P1](https://github.com/kviz781/whales2human/blob/c2af32407541121ff7454f79794532d4a2ae32e4/experiments/s01-113-ici32-vs-dur/score.py).
  Header on line 1. Drop max(line, other_line) of each DominicaCodas
  link. Use CodaType 1+1+3, nClicks 5 and exactly four positive
  contiguous gaps g1–g4 from ICI1–9, stopping at the first missing
  or nonpositive value. Read dates day-first, normalize - and /.
  Group by calendar date across all units, keep dates with at least
  six qualifying calls and both quantities variable. The quantities
  are T=sum of four gaps and Y=log(g3/g2). Repeat with the parent's
  floating point sum and tied midranks before the new comparison.
  Require 3,312 codas on 56 dates and mean Spearman within .0001 of
  −.3287. Stop on unexplained discrepancy.

## Exact order comparison

Use the printed decimals for exact sums and rank the positive ratio
g3/g2 directly by cross multiplication. This has the same order as
its logarithm. Within a date with n calls keep duration midranks.
For the ratio only, break ties uniformly in expectation in **both**
the original and exchanged orders. This leaves the numerator at
midranks and makes the rank sum of squared deviations n(n²−1)/12
in the denominator even with ties. Use the actual centered sum of
squares for duration. Show ordinary Spearman as well. A date without
variation in the original T or Y is excluded from both scores.

With duration ranks x, the numerator is a sum over unordered pairs
i,j of (x_i−x_j) times sign(Y_i−Y_j) divided by two. For the expected
score average that sign over the 16 ways of independently orienting
both pairs of gaps in the two calls. Give tied ratios zero. Average
each score equally across dates. Report the retained fraction with
its full range omitting one whole date at a time. These are finite
averages, not a p-value. Recount the primary result by a second
algorithm and check against exhaustive swaps on a tiny example.

As diagnostics, exchange just the first pair, just the second, and
allow all gap positions to permute. In the last case inversion of
every ratio enforces expectation zero. Also compare the observed
ratio with the disjoint sum g1+g4 alone under the same tie rule.
Re-evaluate the primary comparison on dates with at least 20 rows,
through 2014 and from 2015 separately, then with each of two separate
row filters (all four gaps >.05 s, or both opening gaps each strictly
larger than either closing gap) and finally both filters together.
After any row filter apply the six-row minimum again. Keep the
original type labels fixed, do not infer that a synthetic reordering
would receive the same label. Timing precision, prior selection of
types by shape, common callers and a shared recording date limit any
biological interpretation.
