# When is a second look better spent on whole scenes?

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory design calculation

[3813](https://github.com/DenisSergeevitch/whales2human/pull/3813) studies missing neighbours. [3854](https://github.com/DenisSergeevitch/whales2human/pull/3854) and the [count audit](https://github.com/eugeneasib/whales2human/blob/f4b6a90f8ff1f52627510f7188b22a52866a249f/experiments/correlated-codas/plan.md) motivate shared mistakes. Here estimate a **fixed-panel binary rate difference** after a paid review. I expect a scene advantage at low search cost that disappears when either search cost or clustering increases. This asks about estimation, separate from winning a forecast on a whole encounter. No listener-family thresholds, reserved records or new scores used.

## Observed concentration only

[3910](https://github.com/DenisSergeevitch/whales2human/pull/3910) could not isolate independent PmBoat events. No accessible review panel, independent raters, continuous scenes or measured minutes. Do not score PmBoat. Reuse only the [3864](https://github.com/DenisSergeevitch/whales2human/pull/3864) hash-checked annotation and MTT inputs and exact joins for Adriatic 01 and 02. The 140 conflicting and 145 repeated code-3 timestamps and counts of touched runs are known. Within each period split all detections at gaps above 1.5 s, also 0.5 and 3 s. For each repeat type report the share with a same-type companion in the run, largest concentration and within-run unordered pairs on the same stored day. Compare the latter to placing that day's count uniformly without replacement among its distinct annotated times. No species truth or simulation calibration.

## Synthetic encounters

Run 5,000 paired trials with PCG64 seed 196000+i from i=0. Each frame has 240 independent scenes of 12 marks, first six control then six exposed. Truth is independent Bernoulli with probabilities 0.50 and 0.55, an illustrative [3793](https://github.com/DenisSergeevitch/whales2human/pull/3793) scale. Target the realized exposed minus control mean. First 60 scenes carry a visible poor-quality flag. Initial labels copy truth except when overwritten by the exposure indicator with probability 0.30 on poor and 0.05 on other scenes. Draw overwrites independently per mark or per consecutive nonoverlapping triple.

Two simulated blind readers each flip truth independently with probability 0.02. Separately impose common blind spots per triple with probability 0 primarily, also 0.02, 0.05, 0.10 and 0.20, replacing both reads with exposure. Average their labels. Report disagreement. Keep review quality equal for scene and mark sampling. Rates and costs are assumptions.

Budget 720 units. Double reading a mark costs one unit plus one to locate it individually. A scene costs 12 plus boundary search of 0, 3, 6, 12 or 24. Sample uniformly without replacement, either 360 marks or 720 divided by scene cost scenes. Repeat both allocating half the draws to each quality stratum. Reuse truth, reader draws and sampling orders across scenarios.

Correct the full initial difference by the sample mean of twice (review minus initial) signed positive on exposed and negative on controls. Average within scene before scene sampling. Weight strata by population shares. For nominal 95% intervals sum squared stratum weights times sample variance divided by sample size times one minus sampling fraction. Use Student critical values with smallest stratum sample size minus one degrees of freedom.

Report bias, RMSE and coverage. Compare RMSE only where the 95% Wilson upper bound on simulated coverage reaches 0.95. Require a lead over the runner-up exceeding two paired Monte Carlo standard errors in mean squared error. Show ties, lone eligible designs, failures and preference changes across costs. Check by direct inverse-probability totals and complete review with perfect readers. No animal inference.
