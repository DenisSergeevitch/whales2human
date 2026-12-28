# Can split checks conceal the sign even with equal visibility?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Post-primary extension of [placement-plan.md](placement-plan.md).
In the first rank-two collision the ratios were 15875/17766 and
12995/14706. Both were below one. This can change the decision when
visibility is uncertain. It leaves open whether the observed sign itself
is identified when visibility is neutral and no role intervenes.

## Observation and conjecture

Keep all assumptions of the placement plan. For G, U and V the
two binary answers need not even be paired if they come from the
same accepted population, the same test and random endpoint selection
with known side. In the difficult case rank H = rank [H,Hᵀ] = 2,
write n for the common null vector and D for the diagonal of distinct
bit rates. Check if the sign of

    Δ(H) × product over i<j of (r_j−r_i)

is determined. Δ is the forward three-cell product minus the reverse
product. Try expressing Δ in terms of the scalar relating H−Hᵀ to n,
the scalar relating its adjugate to n nᵀ, and the product n₁n₂n₃.
Use det[n,Dn,D²n] and a solution to G L = V. Treat a zero coordinate
of n and a symmetric H. Check whether a known ranking of bit rates
would suffice for the sign under equal visibility without hidden roles.
Do not infer the magnitude of the odds from a sign.

## Counterexample with unknown ranking

Try r = (1/5,1/2,4/5), r' = (7/10,11/20,79/100) and
v = (3,1,1/2). Let S be the row normalization of the three rows
v_j/(r'_j−r_i). Let w_i be the absolute original row sums.
Rescale the rank-two example from the first plan on both sides by
diag(w) and normalize to form H. Compare H to Sᵀ H S, using C = S C'
and C' with diagonal 98/100 and other entries 1/100. Compare the
entire split-answer law by exact enumeration and the candidate sign
formula against the true parameters. Require positive probabilities,
labels above chance with each diagonal above 1/2, opposite directions
and an admissible observation law. Also check the preceding rank-two
examples, a symmetric table made by averaging that example with its
transpose, and a table with rows (1,1,2), (1,1,2), (3,3,1) divided
by their total. Keep failures. All these ideas were derived after
the previous calculation and before evaluating this construction.
No change to the original finite decisions.
