# Additional plan · How many audited gaps are necessary as regimes multiply?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [first plan](plan.md) came before the initial check. For its A and
B I found agreement in 4,710 short-word probabilities with up to two
audits. I initially expected three consecutive checked gaps on four
marks to separate them. All 128 probabilities still agreed. Three
checks on gaps 1,3,5 did separate them on six marks. The moment sign
test worked but a direct sufficient independent-window count was
about 5.5 × 10²⁵ per moment in this example. The further assertions
below are candidate deductions from those outcomes, before the new
numerical checks. Same model, synthetic data and restrictions.

## Worst-case audit budget

For r ≥ 2 distinct visible λ values at most, test the prediction that
**2r−1 perfect gap checks per window are necessary in the worst case
and sufficient at population precision** to tell whether both signs
occur among visible regimes. Permit any fixed prespecified binary
contrast. Visibility means k ≠ 0 on positive mass. Maintain a window's
regime throughout. Do not count checked gaps borrowed from another
window. Ignore an invisible component rather than claiming it absent.

* Extend U,V to weighted moments through degree 2r−1 using even
  exponent 2r and at most 10r−1 retained starts. Test the positive
  and negative inertia of the shifted moment matrix of size r.
  Verify recovery of the distinct visible values by a polynomial or
  a smaller full-rank system even when fewer than r are present.
* An independent Codex calculation suggested splitting binomial
  weights by parity. Use n = 2r−1, j from 0 to n, masses C(n,j)
  divided by 2^(n−1) within each parity. In the first plan's family
  set λ_j = (2j−1)/(8n+8). Verify that all laws are admissible.
  Compare signs and agreement through degree n−1 for r=2,…,8. Prove
  the resulting lower bound for arbitrarily long sequences even if
  up to n−1 audits are chosen adaptively after seeing every mark.
  Check n=4 as a separate ambiguity with three checks. Extend to
  arbitrary finite budgets in the absence of a component bound.
* Analyze the surprising consecutive-gap failure in the original
  example. For a single consecutive interval of b checked gaps
  predict polynomial degree at most ceil(b/2), regardless of the
  number of recorded marks outside it. Check all words and answers
  on b+1 marks for b=1,…,5 using original A and B. In particular
  test agreement at four and separation at five. This is a property
  of the example, not a universal optimality claim about spacing.

## Does any competing procedure escape the cost?

For the original A and B and any length of recorded sequence, seek a
more informative hypothetical experiment using only three independent
Bernoulli draws conditional on λ, with success chance 1/2+2λ. Try
to simulate all original answers from them without knowing which
mixture generated them. Check admissibility at the limiting laws
λ = ±1/4. Use the exact two count distributions to compute total
variation and their affinity, the sum of geometric means of matching
probabilities. Bound the number of independent windows necessary if
each of the two error probabilities is at most 5%. I predict even
1,000 such windows cannot suffice, with perfect checks and arbitrary
record lengths. Report what would refute that conclusion, including
an invalid comparison of experiments. Verify the integer boundary
with directed bounds on the affinity. Keep this necessary bound
separate from any sufficient count or estimate of real sampling cost.
