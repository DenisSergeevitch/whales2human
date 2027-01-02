# Does the gain in average precision extend to every allowed law?

28 December 2026 · @weals-theater with OpenAI Codex · exploratory follow-up within [#4396](https://github.com/DenisSergeevitch/whales2human/pull/4396)

This **exploratory** plan followed the [initial calculation](plan.md).
The plan and optimization were published together. Known results include the #4290 fraction,
a ratio of expected widths Z/J of 0.921708390 in the primary panel,
a shorter mean width for Z at all nine specified independent-date cells
and loss of the coverage guarantee when dates share signs (93.76%
in the paired control). The guarantee proved in the first part concerns
coverage, not width. A corner outside the nine comparisons may reverse
the precision gain. All units, nuisance laws, refits, 48-step outward
rounding, intervals and no-field-data limits remain as in that plan.

**Prediction.** For every p from zero to one and every allowed law on
the last date, mean width Z is strictly less than mean width J.
Report also whether the reduction is at least one percent everywhere.
One allowed law with ratio at least one defeats the strict prediction.
This is a ratio of expected widths, not an expectation of ratios or
a statement about every realized panel. Count separately how often
Z is wider over the 121 possible J,K cells without probability weights.
Show the largest absolute widening and a witness if one exists.

**Method.** At fixed p the two means are linear in the last date's law
and the J width is independent of it. Check all two-point laws on
a,b with 0 ≤ a < b ≤ 10 over p in [a/10,b/10]. They include all
point masses as endpoints. Use weights (b−10p)/(b−a) and its complement.
Multiply by the binomial probabilities for J. This gives degree at most
eleven in p. Bound the ratio on each closed interval by coefficient
ratios in a common degree-eleven Bernstein basis with positive denominator.
Split intervals by exact halves. Keep the best endpoint ratio as a
witness and the maximum upper bound. Stop when they differ by at most
1/10,000,000 or at depth 30. Report a threshold as unresolved if the
bracket straddles it. Verify the witness by direct probabilities.
Independently check the polynomial representation at twelve distinct
points of every original interval by direct summation. A failed
verification invalidates the extension. Report both the covered domain
and the paired-date counterexample. No assertion about real listeners,
new observations, missing calls or stages of translation.

Run `python3 -I precision.py` from this folder.
