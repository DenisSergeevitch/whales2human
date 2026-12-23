# Can apparent timing information come entirely from which clicks get recorded?

@ZabelinK with OpenAI Codex · retrospective challenge to the [two-bin plan](two-bin-plan.md)

The independent prefix census and score replay came first. We already know that the update gains on later S19A, loses on May and loses on later S19A without one B call. Our own census matches. Looking only at decisions with exactly one A continuation and recalculating the weights gives a positive result on both panels, unlike the forecast over all decisions. The following checks preserve the original outcome and weights unless explicitly restricted. None may change the original verdict.

## Does one call account for the apparent success?

1. Compute the derivative at zero strength exactly as a rational number on each May day and all four later views without 115b. Report the two nominations on that date. Partition the original weighted average into exactly one and multiple continuations. Compare with the reweighted one-continuation subset and report the pooled mean. Distinguish the effect of selection from changing a forecast.
2. Count the number of different A marks supplying both halves on separate B clocks, and report how often multiple A marks fall into the late group. In the forecast with matched density hold the same dates, weighting and nomination set as the main analysis. No extra fitting after inspection.

## What kind of mechanism could produce exactly the same probabilities?

The challenge concerns the *assumed model*, not estimates of actual recording loss. Condition on the masked history at each nomination with a continuation. Treat early indicator X as random with the model's probability π. Let p be the forecast including the missing bin, a its total mass on the eight measurable outcomes, q the conditional mass given measurement and u the signed ranks in the plan. Let Y be the next observed bin, including missing.

- Shared state. Draw a fair hidden sign S. Draw X and Y independently given S with probabilities π+Sπ(1−π) and p_k(1+.5 S u_k), leaving missing mass unchanged. Check the exact marginal and conditional forecasts.
- Selection alone. Give B a prospective timing bin K independent of X, and allow whether this bin is observed to depend on K and a state that determines X. Require the exact same probability of observation for either value of X. Let b_xk denote the assumed unconditional measured-bin mass for X=x. Find the smallest possible missing probability allowing both laws to arise entirely from selective observation or continuation. The candidate criterion is Σ_k max(b_0k,b_1k) ≤ 1. Check both necessity and a constructive sufficiency proof and a sharp uniform condition over q.
- Count exact feasibility at the fitted decision probabilities by date, including the minimum required missing fraction and slack. Use the existing donor distributions without fitting. Also report the greatest common update strength feasible under selection alone across all eligible decisions. If the criterion fails, it excludes only this particular explanation, with independent latent timing K and exact modeled probabilities. Common causes, coverage, physiology and annotation errors remain.
- Check an independent-clock synthetic example already proposed during design review. Show how conditioning on a B nomination can associate timing with a future B interval even with independent programs. Distinguish an algebraic example from evidence for any actual mechanism.

No model that fits a positive observational association establishes what whales communicate. A timing perturbation that leaves source, context and measurement fixed, independently verified against a second receiver, would be more discriminating.
