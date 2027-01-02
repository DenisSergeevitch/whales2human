# Follow-up on the two ends of each block

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

A scope correction before computing the comparison. The earlier
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
threshold of 230 permitted insertions **strictly inside** blocks.
The [new plan](plan.md) permits additions at the ends too. The
discrete combined audit on the grid works through M=210, known
before this check. Is the difference due to the audit, the boundary
convention, or both?

On the same panel and without any verification outcomes:

1. Compute the sharp minimum completed score when retained roles
   are exactly as proposed, separately for both conventions. Try
   all budgets up to 230. For each block maximize the possible
   damage at each cost and convolve over blocks. Recompute any
   threshold witness by constructing the full labels. Check 230
   under the old rule. If that fails, resolve the disagreement.
2. Repeat the combined audit at the earlier interior convention.
   No gaps on a singleton. Charge two necessary changes for the
   first opposite bit in a constant block. Compare all 101 prices
   for the last feasible M, test M=144, 210, 229 and 230, and
   exhaustively check the new bound through length seven with at
   most three interior insertions.
3. Predict a trusted-role threshold of 211 under free endpoints
   and that the interior combined audit succeeds at M=229. If
   either predicted boundary fails, give the residual gap without
   attributing it to a particular relaxation unless demonstrated.
   These are retrospective design calculations after revisiting
   the earlier protocol. They do not measure error rates.
