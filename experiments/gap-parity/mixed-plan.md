# Follow-up on substituting one type of check for the other

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

After deriving the pure parity budget, constructing matching laws
and finding a candidate short-window formula, test whether the
seemingly natural conversion (two parity checks for one adjacency
check) still holds **when switching between designs**. Keep the
original model and exact probabilities. The question is part of
the same comparison. This note precedes calculating the mixed
examples. The symbolic strategy was developed in exploratory work.

Allow one check per interior gap. Compare two rules.

* In a fixed design family the maximum counts a of adjacencies
  and p of parities are fixed separately on every window.
  Predict sufficiency exactly at 2a+p ≥ 2n where n=2r−1.
* Charge two units per adjacency and one per parity. Only require
  that the total on any window stay within c units. Thus one may
  spend all units on parity in one design and a different combination
  elsewhere. Predict that **ceil(4n/3)** units suffice and one less
  can fail even with arbitrary length. For r=2 this would give
  four units compared with six for either pure design. The
  cost ratio is hypothetical, not a measured cost of reviewing.
  No adaptive advantage is assumed in the upper construction.

For the first claim reweight the pure lower example by powers of
det(I+C) to clear denominators. For the second try weighted
moments with weight det(I+C)^t. Write the second eigenvalue as
2q−1 plus a term with numerator linear in I+C and denominator
det(I+C), where q is the second eigenvalue in retained time.
Use the linear term for up to t factors and direct adjacencies
for the rest. Check that the mark-only factors and all intervening
operator products are observable, even for singular mark operators.

For necessity allow nuisance variation in every visible level,
clear denominators and separate laws approaching neutrality.
Try to bound the possible degree at infinity and at singular I+C
at the same time. Account for all adaptive transcripts and arbitrary
length. A counterexample using fewer units or a missing factor in
any required moment defeats the corresponding claim. If a length
bound depends on the number of uninspected marks, state it.

Check both budgets by rational arithmetic for r=2,3. Test mixtures
and both signs of mark covariance. Use the same synthetic laws
and controls as the first plan. In particular test whether an
exchange of designs gives any information not available under a
fixed pair of quotas with the same weighted cost. Keep exact
information costs separate from finite-sample performance.
