# What if some retained clicks should never have entered this stream?

T-4317 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This is an exploratory extension after the parity result and the
compact word construction. The determinant candidate and an example
were derived before this plan. No numeric test of this extension has
run. Use synthetic probability laws only. The question is whether
the sign of the true transition parameter remains identifiable if
a detector sometimes accepts an extraneous click as the next mark.

## Additional observation and assumptions

Keep one regime per retained window, as in the [plan](plan.md).
At each opportunity in state i insert a false record with probability
γᵢ < 1 and leave the state unchanged. Otherwise make one genuine step
with the same miss and retained-label kernels F,D₀,D₁ as before.
The false binary label can depend on i. Its two diagonal probability
matrices sum to Γ = diag(γ₁,γ₂). Use the stationary retained law of
the resulting stream. Define visibility by nonzero lag-one covariance
of those observed marks. Bound the number of visible **genuine**
λ levels by r as before, and keep n = 2r−1.

Between two consecutive recorded marks allow a joint check giving
the parity of genuinely missed starts in that interval and a flag
saying whether the right mark was an insertion. The parity must make
sense even when an endpoint is false. Both answers are exact in the
main test. This is stronger than knowing timing or confidence in the
assignment. The model excludes a false mark that advances the true
state, deletion of a neighbor on insertion, changed order and
assignment errors that only switch the label of a genuine event.
In particular an unresolved click assignment alone cannot supply
the two audit answers.

## Predictions and tests

1. Parity without the insertion flag can fail with every gap checked.
   Try effective transition rows (0.55,0.45) and (0.45,0.55), effective
   miss kernel 0.1 I and retained label-one operator with rows
   (0.4,0.2) and (0.25,0.15). Compare zero insertion probability to
   0.2 in both states, allocating 0.12 to false ones and 0.08 to
   false zeros. Require valid underlying kernels, identical observed
   kernels, nonzero visibility and opposite signs of genuine λ.
2. With the joint check, predict recovery of the visible genuine
   support at the original 2n gap budget in at most 4n+5 retained
   marks. Replace K=I+C of the paired construction by
   K=I+C−2CN, where N is the operator of a false retained mark.
   Keep the rank-one update −2C(I−Q). Verify the determinant ratio
   in original coordinates and the observable moments for r=2,3.
   Include unequal rates, singular mark operators, both signs of
   covariance and λ, neutrality and invisibility. Independently
   expand the possible gap placements. Every C must use the gap
   immediately before a consumed mark. N itself consumes a mark,
   including in the last slot of a piece. The same gap may provide
   both answers. Never request parity before the first mark.
3. For one visible regime, try a separate reconstruction of the
   matrices up to similarity using short observable moments.
   Check whether marginal audits of the two kinds on separate
   windows suffice at this simpler target. Optionally flip the
   two audit answers independently with known probabilities below
   one half and test correction by conditional expectations.

Retire a prediction on failure of its identities, positivity or
observable-word accounting. No claim about the shortest length,
the number of windows for useful power or the feasibility of
collecting these bits at sea. No recordings or identities used.
