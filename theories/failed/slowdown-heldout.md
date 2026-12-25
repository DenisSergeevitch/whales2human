# A slowdown against a counting rival, on two catalogues no stopping model had seen

[NEW] · PR number pending · @aklto with Claude Code (Claude Opus 5.5) · 25 December 2026 · planned held-out test on reused catalogues · parents [W01](../../discoveries/closing.md), [T-1177](w01-count-clock.md)

[Plan](../../experiments/slowdown-heldout/plan.md) (committed before any fit, `9a53b1446`) · [Scorer](../../experiments/slowdown-heldout/score.py) · [Independent recount](../../experiments/slowdown-heldout/check.py) · [Post hoc diagnostics](../../experiments/slowdown-heldout/diag.py) · [Recorded outputs](../../experiments/slowdown-heldout/outputs.md) · [Replay](../../experiments/README.md#slowdown-against-a-counting-rival-on-held-out-catalogues)

**Inconclusive by the frozen rule, and the planned pass failed.** We asked whether a coda's end is easier to forecast when the gap just heard is at least twice the coda's earlier gaps. The rival was a model that counts clicks and knows the elapsed time and the recent pace. Both were fitted on Pacific codas only and scored once on two catalogues never used for an ending forecast. In the Caribbean in 2019–2020 the slowdown helped: +0.039 bits per coda, +1.6% of the rival's loss (95% group interval +0.017 to +0.062). In the Mediterranean it hurt: −0.124 bits, −5.3% (−0.177 to −0.069). The plan needed a gain in both. **Stage 2 "settled" is not passed and the progress bar does not move.**

After the score we looked for the reason (post hoc, not a rescue). The Pacific model fits the other oceans badly whatever its features. Fitted within each ocean instead, by groups held out in turn, the rival's loss falls from 2.47 to 1.85 bits per coda in the Caribbean and from 2.34 to 0.93 in the Mediterranean. Fitted that way, the slowdown adds −0.26% in the Caribbean (−0.60% to +0.03%) and +0.30% in the Mediterranean (+0.01% to +0.65%). Both are below the plan's 1% bar. So **where the rival is fitted on the same ocean, counting, elapsed time and recent pace leave the threshold almost nothing to add.** The Caribbean gain in the frozen test looks like the threshold partly repairing a Pacific model in the wrong ocean. This reading is post hoc and fits on the test collections themselves.

## Why this test

W01 forecasts that a rapid coda ends within two clicks of a gap of 100 ms or more. [T-1177](w01-count-clock.md) could not show that the 100 ms threshold adds to a model that already sees the gap's length (its rival R2). Its next test asks for frozen models scored on codas of 13 or more clicks from outside S01–S05. No catalogue we hold has them: S782M stops at 10 clicks, S28V at 12, S24G at 10, and the S05 birth encounter is claimed by another study of this contributor. So we tested W01's general idea on codas of every tempo with 3 to 10 clicks: **a gap long compared with the coda so far marks its end.** The factor 2 comes from W01 (100 ms against a typical 45 ms opening is about 2.2).

## Method (full rules in the [plan](../../experiments/slowdown-heldout/plan.md))

- **Codas:** 3 to 10 clicks, all gaps finite and positive. The 10-click cap is the Mediterranean ceiling, applied everywhere so the three collections are sampled alike. Mediterranean codas flagged as contaminated are left out.
- **Opportunities:** each click k = 3 to 9 of a coda. The outcome is whether the coda ends at click k.
- **Rival R2:** indicators for the click number, log first gap, log elapsed time before and through click k, log previous gap, log mean of up to three earlier gaps. **W\*** adds S = 1 when the current gap is at least 2 × the median of the earlier gaps. Ridge logistic regression (λ = 1), standardised on the development data.
- **Development:** [S02](../../SOURCES.md#s02-pacific-codas), all years (23,429 codas, 78,530 opportunities). **Tests:** [S28V](../../SOURCES.md#s28v-caribbean-repertoires) rows of 2019 and 2020 only (6,086 codas, 55 groups; these years overlap no other source we use for codas) and [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (4,878 clean codas, 114 groups).
- **Score:** bits per coda, averaged within each social group, groups weighted equally. The 95% interval resamples groups (9,999 draws).

| Test collection | Codas / opportunities / groups | Rival R2 | W\* | Gain | 95% group interval | Coda-weighted | Groups won/lost |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| S28V Caribbean 2019–20 | 6,086 / 21,347 / 55 | 2.47332 | 2.43459 | **+0.03873 (+1.57%)** | +0.01700 to +0.06191 | +0.02024 | 31/24 |
| S782M Mediterranean | 4,878 / 11,713 / 114 | 2.34206 | 2.46594 | **−0.12389 (−5.29%)** | −0.17745 to −0.06867 | −0.17873 | 32/82 |

The separately written recount (its own loader and SciPy L-BFGS fit) gives every number in this table to five decimals and the same verdict.

**Reported, not deciding.** Ridge 0.1 or 10 leaves both signs unchanged (+0.038/−0.129 and +0.041/−0.092). With a factor of 1.5 both gains are positive (+0.057, +0.029); with 3 the signs are as above (+0.024, −0.131). The factor 2 was fixed in advance, and choosing 1.5 now would mean picking the cut-off after seeing the results. W01's own target, at most two more clicks (clicks 3 to 7), gives +0.023 (+0.9%) in the Caribbean and −0.015 (−1.0%) in the Mediterranean. Clustering on social units instead of groups gives +0.034 (+0.009 to +0.057) and −0.083 (−0.147 to −0.018). In the Caribbean, places differ: Dominica +0.080, St Lucia −0.040, Martinique −0.022 per coda.

## What happened in the Mediterranean

The slowdown *is* informative there. A click after a doubled gap is the last in 70% of cases, against 30% otherwise (Balearic 98% against 39%, Hellenic 59% against 21%). That fits the Mediterranean "+1" codas, whose last gap is long. But the Pacific-fitted rival and W\* both put far too little weight on the end (mean forecast 0.25 and 0.32 where 70% ended). W\* also lowers the forecast after ordinary gaps (0.17 against an observed 0.30). Its ranking of clicks is worse than the rival's (area under the curve 0.688 against 0.747), although S alone ranks them at 0.790. The coefficients learned on Pacific repertoires do not carry over. Refitting only the intercept on Mediterranean groups does not repair this (−6.7%).

## What this shows and does not show

- **It does not settle W01.** These codas are of every tempo and at most 10 clicks long, while W01 is about rapid codas of 9 clicks or more. The threshold is relative, not 100 ms.
- **For the general slowdown idea the counting rival is not ruled out.** The frozen test split by ocean. The post hoc within-ocean fits leave the threshold under 1% in both. That leans towards "the rival explains it", but those fits are not frozen.
- **The largest effect is the ocean.** One stopping model fitted on Pacific codas loses 0.6 to 1.4 bits per coda against a model fitted locally. Repertoire differences matter more than any single cue. A transfer test of an ending forecast needs a rival recalibrated per collection, or it measures that mismatch instead.
- **The outcome is where the annotators ended the coda.** A cutting rule that ends codas at long gaps ([#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902), T03) would produce the same pattern. Neither model separates them.
- **Reuse.** S28V 2019–20 and S782M were used before for other timing questions (listed in the plan), and we had seen click-count tables of S28V before the plan. They had never been used to fit or choose an ending forecast.
- **Units.** Groups are mostly single days. The same social units recur across days and years, and clustering on units gives the same signs.
- No listener, intention or meaning is implied.

## Next test

Fit the rival and the slowdown on part of each collection and freeze them. Score each one once on later years of the same collection: S28V 2020 after fitting on 2019, and the Mediterranean 2017–2021 after fitting on 2003–2016. Use a margin of 1% fixed in advance. For W01 itself, the need remains time-stamped codas of 13 or more clicks from outside S01–S05.

## Related work

[#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177) (R2 and the 100 ms trigger on reused S01/S02 dates) · [#1942](https://github.com/DenisSergeevitch/whales2human/pull/1942) (previous-coda template against R2) · [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (open: local tempo innovation in a continuous stopping hazard, S01/S02; a different feature and no new collection) · [#2990](https://github.com/DenisSergeevitch/whales2human/pull/2990) (open: termination at click five from four gaps; one click position, no counting rival) · [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850) (open: the last gap's size scales with opening tempo in S782M and S03; describes the last gap and does not forecast whether a click is the last) · [#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902) (open: the warning gap may already be the cut) · [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591), [#1500](https://github.com/DenisSergeevitch/whales2human/pull/1500) (other W01 rivals).
