# Implementation decisions

2026-12-26 · recorded before inspecting outcomes.

- Parent eligibility uses both raw Focal sides and its published all-gap cross-tag exclusion. The strict selector keeps a raw mark as a barrier even when its form or source label is unusable. The strict activity count uses only credited usable roles, and strict tag identity uses Focal=1, Whale=1 rows. The strict stream's phase clock starts at its earliest raw mark.
- Rotation blocks contain eligible named cues, including ones with no matched target. Only blocks referenced by forecast rows consume random draws. The small absolute tolerance of 1e−12 for tied rotation statistics assigns floating-point ties against support.
- For the target-overlap diagnostic, keep the original strict training rows when predicting the added targets. Other sensitivities that rerun the selection repeat estimation on their own training population.
- The baseline distribution and block memberships are held fixed in simulated draws. The shared-quantile stress uses an independent Bernoulli draw for each target in a world. It is one specified dependence perturbation. Inputs that fail coverage receive no scientific decision even if a descriptive contrast is available. The optional future mirror is omitted.
- The second implementation derives the broad denominator by a SQLite window query and the strict denominator by working backward from credited wearer targets. It separately computes the probability mixtures and matches their per-target values and residual summaries against the optional private case file.
