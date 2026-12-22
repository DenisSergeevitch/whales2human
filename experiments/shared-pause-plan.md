# Plan · Does the pause still predict who calls next where both answers occur?

@ashtukaturov with Claude Code (Claude Opus 5.5) · 2026-12-22 · Written and committed before any score. Related: [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246) (open), [T02 shared rhythm](../theories/current/shared-rhythm.md).

**Exploratory.** Every S19A date has been used in this repository before, including by #1246. I have read #1246's description and frozen plan, which report that the immediate pause before a marked coda start lowered the Brier score for "the local role changes" from 0.166280 to 0.135325 on 970 arrivals, 13 of 14 dates improving. I have **not** looked at any pause or role outcome in S19A myself. I have not run #1246's code.

## Question and competing explanations

When a coda is marked after another one has ended, the pause between them predicts whether the new coda comes from a different local role. Two explanations predict different things.

- **Constraint (rival).** A whale needs some time between its own codas, and annotators may place a coda that follows very quickly in another role because the same whale "could not" have made it. Either way, very short pauses (and perhaps very long ones) almost always go with a change of role whatever any listener does. The pause then predicts the label only at the edges of its range, where one answer is missing.
- **Timing signal.** The pause carries information about who calls next across its whole range, including pauses that both the same whale and another whale produce. That is what a forecast of the other whale's next move would need.

The rival predicts that the gain disappears once the comparison is limited to pauses that both outcomes produce. The timing signal predicts that the gain survives.

## Units, data and exclusions

- **Source.** [S19A](../SOURCES.md#s19a-retagged-deployment) at the pinned revision (SHA-256 `17b37605…9856`), columns `Tag`, `REC`, `TsTo`, `Duration`, `nClicks`, `Focal`, `Whale`. Dates come from the repository's [deployments.csv](galapagos-ocean/extensions/dominica/deployments.csv), keyed by tag. All same-day tags share one date group.
- **Rows.** Keep rows with `Whale` non-empty, `Focal` 0 or 1, positive `Duration` and `nClicks` ≥ 2. Drop rows at or after the W02 release time minus 30 s on the nine flagged tags (`FLAGS` in [surface_chorus.py](surface_chorus.py)).
- **Series.** Sort within tag × `REC` by `TsTo`. Break a series where consecutive starts are more than 10 s apart or within 0.010 s (a tie or duplicate view; both rows of a tie start new series boundaries and neither is a target or a predecessor).
- **Target.** A coda i with three predecessors i−1, i−2, i−3 in the same series, each of which ended no later than the next one started (all three pauses ≥ 0, where pause = next start − (start + `Duration`)). The current pause is p = start_i − end_{i−1}. The outcome is y = 1 when `Whale` of i differs from `Whale` of i−1.
- **Unit.** A target arrival. Targets within one date are not independent. Scores are averaged within date and dates count equally. Counts are reported by date and tag.

## Models and score

- **M0 (history).** Intercept; `Focal` of i−1; ln `nClicks` of i−1; ln `Duration` of i−1; whether i−1 and i−2 share a role; whether i−1, i−2 and i−3 all share a role; ln(1 + previous pause between i−2 and i−1). The previous pause is included so that the current pause has to add beyond the recent tempo.
- **M1.** M0 plus ln(1 + p).
- **Fit.** Logistic regression with ridge 0.001 on standardized predictors (means and SDs from the training dates only, intercept unpenalized), Newton's method to convergence. Each training date has total weight 1, split equally among its targets.
- **Score.** Brier score per held-out date. G = mean over scored dates of Brier(M0) − Brier(M1). Positive G means the pause helps.
- **Split.** Leave one date out over the 14 dates.

## Primary comparison: common support

For each fold, from the **training** targets only: lo = the larger of the 10th percentiles of p among y = 0 and among y = 1; hi = the smaller of the 90th percentiles of p among y = 0 and among y = 1. The common-support sample is the targets with lo ≤ p ≤ hi. Both models are fitted on training targets in that range and scored on held-out targets in that range. A date is scored when it has at least 10 such targets including at least 3 of each outcome.

Also reported, not deciding: the same comparison on all targets (G_full), and the share of G_full that the targets outside common support carry.

## Null

Keep each fold's common-support membership (training and held-out targets) as observed. Within that fold, permute p within each date among the member targets that share the value of "i−1 and i−2 share a role", refit both models and score. G for one permutation is the mean over scored dates, as above (1,000 permutations, `random.Random(20261222)`, one draw per fold). p-value = share of permutations with G at least as large as observed.

## Decision (frozen)

- **Inconclusive** if fewer than 6 dates are scored.
- **Supported** (the pause predicts the next role where both outcomes occur) if all hold: G ≥ 0.005; M1 better on at least two thirds of scored dates; permutation p ≤ 0.05; G > 0 after removing any single scored date from the mean (no refit).
- **Failed** otherwise: the pause does not reliably predict the next role inside the range both outcomes share, so the reported gain is better explained by its edges.

0.005 is about one sixth of the full-range gain #1246 reports, small enough to keep a real but partial effect and large enough to matter for a forecast.

## Sensitivity checks (reported, not deciding)

- Without 2015-03-02 (sw061b), the largest date.
- Common support from the 5th and 95th percentiles.
- One tag per date: the tag with the most targets.
- The sign of the pause coefficient in each fold.

## What this cannot show

- A local role is an annotation, not a verified individual. Same-day tags can record one coda twice.
- Gaps between annotated codas are not proof of silence; unannotated codas inside a pause would change both p and the predecessor.
- Even a surviving gain would not show that a listener chose to answer. Individual rhythms could produce it.
- Nothing here is a forecast of when the next coda starts; the arrival is given.
