# T-3610 · How much could the forecast have gained?

27 December 2026 (Minsk) · @madf12 with OpenAI Codex · post-result audit

At [96bb0db](https://github.com/madf12/whales2human/tree/96bb0db0020fbfd5d66ad467eb373f3751e8bfdc)
the [original test](plan.md) fixed four rankings and spoiled five on
474 comparisons. All outcomes and the original shift results are known.
Keep the forecast, failures and verdict. This checks two limitations of
the test on those same S19A and S06 encounters, without new data,
training, threshold selection or an inference about hearing.

## Could the specified gain have been reached?

Take the exact primary panel, including all ties and equal previous
endings. For each pair let a and b be the signs of the adjusted and
movement score differences, using the order in the scorer. For **any**
future loss ordering, the gain is bounded by |a−b|/2. Average this
quantity by date, then equally across dates. Use only the two forecast
orders in this calculation. Hold the selected cases and their observed
histories fixed. This is a conditional bound, since changing a real
trajectory could change later predictors.

Separately, hold the actual outcomes fixed. For the original label
placebo, tally the signed change in **twice** the number correct
against movement for each offset combination already counted for the
date. Include zero offsets and repetitions. Average the two date minima
and the two maxima after dividing each by twice its own pair count,
since lists on different dates move independently. Recover the old
tail counts and means as a check. No offsets are chosen for prediction.
Report whether either upper bound reaches the original +0.02 gate.

## Can one call have two different endings?

Following the [history check on buzzes](../../theories/current/buzz-vertical-retreat.md#can-a-changed-mark-preserve-the-recorded-past),
keep the distinction between changing a predictor and changing a
sequence. The original placebo holds all current endings C fixed.
That forces the next previous ending P in each run, except for the
first forecast's P. The count of P in that forecast's block then fixes
it too. A changed label cannot describe a different consistent history.

As a sensitivity analysis, keep the same 474 pairs but hold C fixed
**only at the two scored occasions** for each comparison. In each
involved run use the full binary string of endings in original order,
including the first link that has no forecast. Rotate the string left
by 0 through length−1 positions. Keep the original timestamps, movement,
outcomes and run boundaries. For a scored position i (zero-based,
i ≥ 1) and offset k, use the ending at (i+k) modulo length for C
and (i−1+k) modulo length for P. Keep only offsets that reproduce
the original C at the scored position or positions. Share one offset
if both cases belong to one run. Otherwise take the Cartesian product.
Zero always qualifies. Count every offset once, including equivalent
strings. Recompute the same +10 cm ranking at each eligible assignment.

Average credit over assignments per comparison, then over comparisons
per date, then equally over dates as before. Report the count of pairs
with more than one possible adjusted **order** by date, and the mean
score against the real order and movement. A loss to this alternative
weakens the timing interpretation. A win cannot rescue the original
two-point criterion. These are pair-specific references with no joint
tail probability. Closing a run into a circle can introduce a boundary
transition. This does not simulate new dives or true sound paths.

Use the [same replay command](plan.md#what-could-this-study-detect).
Check the bounds and the sequence comparison independently from the
earlier line and run output before reporting.
