# T-3810 · A control for filtering and changing sample sizes

Performed by: @weals-theater with OpenAI Codex
· [Result](../../theories/current/tempo-support.md) · [Plan](plan.md)
· [Scores](score.txt) · [Independent check](check.txt)

## Replay

Python 3.12, standard library only. Save [the original analysed
CSV](https://osf.io/download/hvj6k/) as `S782M/med.csv` in an
external directory D. The programs check the SHA-256 in the plan.
From the repository root run both commands.

```sh
python3 -I experiments/tempo-support/score.py "$D/S782M/med.csv"
python3 -I experiments/tempo-support/check.py "$D/S782M/med.csv"
```

Expect 1,153 and 422 comparisons, 57 and 41 dates. The four
date means round to .64349871, .55690347, .51995182 and .52096335.
Removal SD rounds to .02520239. First the original repeat rule,
then the [current one](../mediterranean-repeats/README.md).
The four scores, SD and deletion margins agree in each main and
different-click test. A third Codex agent independently reconstructed
the primary result and its SD from the plan. Same observations
throughout. The only post-score additions are descriptive arithmetic
on the same scores and variance terms.

[S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh,
Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) and
the Balearic and Hellenic survey teams. Derived summaries under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
No recordings, coordinates or individual catalogue rows included.

## Reuse with other rank comparisons

First apply the rule to the original counts and medians (A).
Then select the surviving comparisons but score them with the
old medians (B). Draw down each cell to its surviving count at
random (C). Finally score the actual survivors (D).
This extends the fixed cell counts of [T-840](../../theories/current/type-flags.md)
and the weighting cautions in the [chance guide](../../theories/current/chance-summary.md#before-you-score).
To use this control elsewhere, preserve the matching keys of every
observation. A cell can shrink or disappear. The method does not
allow relabelling, splitting or bringing in new observations.

- In [score.py](score.py), `distribution(spans, keep)` returns a
  histogram of medians under uniform selection without replacement.
  Use integer ticks, decimals or fractions. For a sorted length n
  list, count subsets by the middle selected position. With zero-based
  index i and 2h+1 draws the multiplicity is
  `choose(i,h) choose(n−i−1,h)`. For 2h draws with middle indices
  i and j it is `choose(i,h−1) choose(n−j−1,h−1)`. Intermediate
  positions cannot be chosen. Ties contribute once per possible
  subset. Equal median values add their counts.
- For the rank comparison a cell key is (visit, file, label) and
  visit is (date, area, group). Supply dictionaries of lists of
  spans keyed this way before and after selection. Omit empty cells.
  With `keys = list(graph(after))`, call
  `mu, cov = Thinning(before, after).moments(keys)`. Then
  `mean(mu)` is C and `variance(cov, weights(keys))` gives its
  variance under removal. For a pooled result set `pooled=True`
  on both mean and weights. The keys produced by graph always
  compare files in sorted order.
- Example by hand. One form in file X spans 1, 4 and 5 ticks,
  compared with a single 3 in Y. A second form always spans
  longer in X. The original medians agree in rank. Keeping one
  of the three spans in X uniformly gives agreement in two out
  of three cases. If a rule retained 4, observed agreement would
  be one. The control would still give 2/3.

## Why the repeated cells matter

For a pair of forms the score is `(1 + S T)/2`, where each sign
is −1, 0 or +1. A tie thus earns half. Independently chosen
subsets for different cells give independent signs for distinct
forms. For the variance, two comparisons can share
a file and form. Reuse the **same** randomly drawn median for
that cell throughout. For each form separately, multiply mean signs
for independent file pairs. If one endpoint is shared, average the
product of the two conditional mean signs over the shared median.
For identical file pairs use the probability of a non-tie.
Multiply the results over forms, subtract the product of the
two mean sign products and divide by four to get covariance.
Sum the weighted diagonal and twice the weighted off-diagonal.

[check.py](check.py) reads columns separately, converts to integer
nanosecond ticks, takes label pairs before file pairs and builds
the median law by including or skipping each row. Its variance
check uses a different identity. Two distinct comparisons can
share at most two cells. For each sign product take conditional
means given each cell, subtract the overall mean, then obtain
two-cell effects by subtracting the mean and both one-cell effects
from each two-cell conditional mean. Under independent draws
these projections are orthogonal across distinct subsets of cells.
Sum weighted effects on the same subset before squaring. Any
remaining variance involves three or four cells and contributes
only on each comparison's diagonal. Divide by four for the score.
A separate toy check in score.py exhausts 162 joint subsets,
including ties and overlapping pairs. Its mean is 65/162 and
variance 401/26244.
