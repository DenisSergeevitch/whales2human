# Follow-up · Before spending a perfect gap check

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [initial sign calculation](plan.md) and [audit budget](budget-plan.md)
are known. The coarsest independent-window bound in the original example
was about 5.5 × 10²⁵ per moment using three terms. The information
bound from a more informative experiment requires at least 20,560
windows in total. The large gap between them does not by itself
identify a usable design.

Use the original A and B and the test for at most two visible λ
values. We now have a two-term expansion of V into C F C and
C Q R C. A window of 19 retained starts suffices for all four
contrasts U^(4−j)V^j. Use distinct independent windows for each j
and preselect j. Each V either asks for nonadjacency in its central
gap on four marks, or for adjacency before the last pair on five.
For a path through these choices, the sign factor is the product
of eight differences of successive paired marks. It is zero or ±1.
There are 2^j paths, each with a computable mark factor before
spending any audits.

**Question.** Can we omit every provably zero term, using the marks
to assign checks without changing the target? Sample uniformly among
the R0 paths with a nonzero mark factor and return R0 times the
selected signed factor if all requested answers match, zero otherwise.
For R0=0 return zero without checks. Always keep the window in the
denominator. Pay for every requested gap even after an early mismatch.
Compare with sampling among all paths with multiplier 2^j, paying
even on a zero product.

Prove unbiasedness and compare conditional second moments. Provide
an executable scorer with checks for length, missing answers and
invalid values. Evaluate the fraction of all windows needing any
checks under the new rule for j=1,2,3 in A and B. These share
the same mark law. I predict at least 90% savings for j=3. Predict a
strict reduction of the expected second moment for j=3 in both
mixtures. Check integer counts using every length-19 binary word
including padding, and verify by summing the corresponding hidden
transition probabilities. Report disagreement if either calculation
fails. For each mixture compare the average score to its theoretical
moment. Keep the 5% simultaneous error rule conservative. A saving
in checked gaps does not recover the many independent windows needed,
validate a gap by silence, or measure actual costs.
