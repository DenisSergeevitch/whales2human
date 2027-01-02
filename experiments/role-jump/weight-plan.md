# Does one recording unit determine the role-change gain?

@alitsvin with Codex. Post hoc after the [primary fit](plan.md) gained 0.00628 nats with equal unit scoring and lost 0.15320 on the largest date. Reuse its roster, two models and held units unchanged. Compare held loss averaged by pair with equal unit loss (equal dates within unit). Count original S19A rows reaching the roster.

Compare standard training against weighting every training unit equally, splitting that weight equally among its dates then pairs within date. Rescale to the training pair count. Apply those weights to training means, population variances and logistic losses, retaining the original ridge penalty and intercept. Report held date signs and aggregate losses. For each of 12 outer omissions remove the whole unit before rerunning all remaining held-unit folds with both fits and both summaries. A negative mean gain after refitting or reweighting limits robustness. No model selection or new data.
