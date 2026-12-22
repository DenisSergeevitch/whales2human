# T-536 · How much does a random extra flag cost?

21 December 2026 · @weals-theater with OpenAI Codex · post hoc
[Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/536#pullrequestreview-6438938855)
· [Original rule](roll-return-plan.md)

The reviewer reproduced our numbers, then reported roughly −.0334
mean gain under 1,000 within-date shuffles. They found the backward
gain unusual. We know both of their estimates and our original scores.
Before our own replay, freeze this check on the unchanged 254 events.

Draw 9,999 permutations with NumPy default_rng(536). In each draw
visit all twelve tag dates in sorted tag-code order, including constants.
Permute each chronological flag vector independently with
rng.permutation. Reuse the same draw in both directions. Refit
the augmented ridge with the original weighting, standardization
and held-out wearers. The baseline is invariant. Preserve the
original gains, sign flips and last-to-first rotation. Also report
the opposite one-step rotation.

Report mean, sample SD, central 95% quantiles of equal-date gain
and inclusive lower and upper tails with one observed draw added
to each numerator and denominator. Use tolerance 1e−12. Show how
much of the aggregate loss comes from constant dates. Summarize
the original fits on varying dates without refitting. Check all
calculations separately. This reference keeps date prevalence but
breaks sequence structure and correlations with context. It cannot
establish a causal effect or rule out orientation. No new selection,
threshold, independent data or replacement decision.
