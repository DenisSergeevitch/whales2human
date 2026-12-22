# Checks after the first score

[Plan](unexpected-click-plan.md) · [Initial code](https://github.com/artkruglov/whales2human/commit/2101e369a37c7a8524d6734a3638c6c85ce137ae)

The 461 matched overdue positions gave 0.685 vs 0.917 B clicks
across 12 S19A dates, with 55/4096 one-sided flips as large or
larger. The early and later means agreed in sign. Fast went the
other way. Slow lacked support. Of the 461 overdue cases, 414
were A endings. No double gap passed the recovery test. May gave
1.141 vs 1.014 clicks for overdue. Keep those results fixed.

**Additional diagnostics chosen after seeing them.** Could the
two voices simply be about to finish together?

- Count B clicks after p but before 0.8 P, when there cannot yet
  have been an ordinary A continuation, and up to the deadline.
  Compare how often B had already made its last mark at p and by
  the deadline. Show the difference when both B rows have a mark
  at or after D. This uses future data and can select away a response.
- A prefix predicts whether a series usually continues as well as
  the next interval. Find the 21 nearest early prefixes as before,
  now **including endings**. Estimate the fraction with a next click
  before 1.6 P. Show high expectation (at least 80%, 10 neighbors
  minimum). Rematch controlling for that fraction within 0.10
  and exact A position. Check ordered labels too. Show the case
  where A actually returned separately by date and note repeated
  use of a control. Report omitting dates with fewer than five
  exposed pairs and the influence of equal weighting.
- Inspect peak support in S04 for every roughly double gap, not
  only ones with a steady prefix and recovery. Flag other marks and
  displaced windows. Check prior B-tag movement for both members
  of matched comparisons with clear focal B and count reciprocal
  label support. Two tags with similar timing are no independent
  proof of source.

These are checks of a timing association in the original sample.
None changes the test thresholds or creates an independent test.
