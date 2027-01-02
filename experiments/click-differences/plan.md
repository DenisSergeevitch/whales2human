# Which click could have moved between two annotations?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· exploratory measurement audit, all observations reused

A late mark lengthens one gap and shortens the next. Can two lists of
five clicks put a **lower bound** on disagreement about the middle
click, even with arbitrary linear changes of pace in the measured
gaps of each call? The rival is disagreement about other marks,
possibly correlated across successive clicks.

This follows [#3207](../../theories/current/interior-gap-covariance.md)
by @SeiOkami on the same recordings. That comparison found negative
covariance between two adjacent between-view differences. Here two
affine-invariant contrasts must agree with a single set of nonnegative
variances. Their complete 2 × 2 covariance can distinguish some middle
contributions from all combinations of other **uncorrelated** errors.
Compare [#3523](../gap-contrast/README.md),
[#3555](../gap-factorization/README.md) and
[#3972](https://github.com/DenisSergeevitch/whales2human/pull/3972)
on single-view gap contrasts and common bends.
[#3447](https://github.com/DenisSergeevitch/whales2human/pull/3447)
and [#3464](https://github.com/DenisSergeevitch/whales2human/pull/3464)
give reasons to question correspondence. I know their results, earlier
matching counts, the tables, prior order and clock analyses, and the
algebra below. I have not run these matching rules or covariance tests.

The input is two completed lists, with no emission, arrival, hearing,
sender, recipient or behavioural forecast inferred. Both clocks are
local. Changing paths, an echo, a missing click, a common annotator
and links to the wrong calls can all matter. I will not treat either
recorder as ground truth. Codex will implement the calculation and an
independent check. No transfer or progress claim.

## Matching before looking at gap lengths

Read the original UTF-8 [S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV (Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale
Project) at revision aab40e2, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the three date pairs of [#3207](../recheck-interior-gap-covariance/plan.md)
in this order, 29 April 2014, 31 March 2015 and 1 April 2015.
Select by Tag ending with three-digit day of year followed by a or b,
A and B respectively. No other tags. The two 2015 dates form one
encounter. S01 is a reused view. No new split or reservation.

Use all finite recorded starts (TsTo) for clock estimation, including
calls of other lengths. Keep decimal input times exact. The
[known issues](../../tools/known-faults.md) and #3207 motivate
excluding starts in [1009.2,1023.2] seconds on B on the first date
and [6422,6432] seconds on A on the third, guarding the preceding
ten seconds without inspecting durations. Split the third date at
that interruption into two A segments, each compared with the
entire B list. Other dates have one segment each.

1. Within each segment round **all** B minus A start differences
   to whole seconds, nearest with ties to even. Require a unique
   largest bin with at least five entries as in the clock check of
   #3207. Use the median unrounded offset inside it, averaging the
   middle two when needed. Otherwise abstain on that segment.
2. Propose every pair within .25 s inclusive of this median. Keep
   a link only when each endpoint has exactly one proposal across
   the whole date, **before** checking length, type or timing.
   Repeat with +30 and −30 s added to the fitted offsets, with
   proposal uniqueness recomputed. The controls measure some chance
   links. Stable offsets, source separation and physical identity
   remain uncertain.
3. For each of five, six and seven clicks separately, take matches
   for which both integer nClicks equal that size and every required
   ICI in both records is finite and positive. Record counts from
   starts to usable pairs, rejected and shifted matches, sub-15 ms
   gaps and identical interval vectors. Keep these last two types
   in the main calculation. No polarity, type, role or level filter.
4. Only after matching compare against the S19A links in
   [#3074](../../tools/coda-pairs.md) by @lemonleks,
   tools/coda-pairs.csv SHA-256
   `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`,
   taking line and other_line in either order (header 1). Rerun on
   the intersection. This sensitivity conditions on timing again.
   Separately rerun on nonidentical pairs with **all** listed gaps
   at least .015 s. Keep all source locators private.

## What is identified under the model?

For K clicks number positions from 0. For a linked pair the difference
of inter-click intervals A minus B in milliseconds is

    d_i = mu_i + a + b i + e_(i+1) − e_i .

A fixed shape mu can differ by date. The level and slope can be
different for every pair and can depend on all e. Each e is a
**difference** of marking or timing displacements at one click.
The identifying assumption is zero covariance between distinct e
within a date after all matching and selection. Unequal variances
are allowed. A shared error cancels. Arbitrarily large common errors
cannot be bounded from their differences in this additive model.

For each pair form consecutive second differences z_i of d. Each z
equals a constant plus the coefficients (−1,3,−3,1) applied to four
successive e. Compute sample covariance S of z within date, dividing
by n−1 for n ≥ 2. Pool by equal dates within encounter and equal
encounters. Omit unsupported dates only in descriptive outputs.

* Five clicks (primary). Write v=S00, w=S11 and r=−S01. I predict
  the sharp range of the middle variance under the model is

      L = max(0, (10r−3v−3w)/36)
      H = min(r/9, (3v−r)/18, (3w−r)/18).

  Test that every value in this interval is achievable and L > H
  rules out an exact representation of that matrix. Give witnesses
  for compatible endpoints and counterexamples without the assumption.
  Compare to fitting **no** middle displacement. Seek a positive
  lower bound in each encounter and in the pooled data.
* Six clicks. Check the predicted equality 3S11 + S01 + S12 − 5S02 = 0.
  Seven clicks. Test whether all seven variances are identifiable
  from the ten distinct covariance entries. Use exact linear
  elimination on the outer products of the click coefficient columns,
  ordered by position. Report rank, residual constraints and existence
  of nonnegative solutions for both sizes. If too few pairs, report
  coverage and rely on algebra and synthetic checks only.

## Stress tests and decision

For the primary comparison require at least two matches on each
date, at least ten in each encounter as in #3207, and **fewer**
usable shifted pairs in each encounter at each shift. Otherwise
correspondence is inconclusive. To call a positive lower bound stable
on this panel require L ≤ H and L > 0 on both encounters and the pooled
matrix in all three selections. Also require this on the primary
selection under every simultaneous deletion of at most one pair per
date, keeping at least two per date. Test by extrema of the linear
inequalities over independent date choices, including no deletion.
Give the worst margins and retain the original result on failure.

Finally relax the assumption about different positions. With zero
middle variance and maximum absolute correlation ρ among the other
four displacements, seek the **least ρ needed for the observed scalar**
k = Var(z0−z1)/Var(z0+z1). A positive L means k > 4. For k > 4 test
the candidate sharp bound (k−1)(k−4)/(3k²−5k−4), with 1/3 at infinite
k. If the denominator variance and numerator both vanish abstain.
Do not infer compatibility of the entire covariance from this ratio.
Construct equal-score examples and check the extremum independently.

These checks describe compatibility of sample moments. The model
predicts population moments. Sampling error can take a sample matrix
outside the allowed set. The two reused encounters will not support
a population rejection or precision claim. Follow
[the chance guide](../../theories/current/chance-summary.md).
