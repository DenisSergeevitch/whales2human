# Can another role improve a fourth pulse estimate beyond the wearer's first three?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Three [unresolved forecasts](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/texture/results.tsv)
improved slightly on a linear baseline but lost to a constant.
We know those scores and the related [largest step test](https://github.com/DenisSergeevitch/whales2human/pull/897),
including its alternate-tag counts. No new comparisons scored.

Use the same [S19A](../SOURCES.md#s19a-retagged-deployment) version and
[72 triples](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/both/handoff.py)
on 11 dates. P and B share a known wearer, A is the intervening
other role. Require all four pulse-spacing estimates of each call
in [1,10] ms. At B3, conditional on B4, test three positive slopes.
Letters index measured within-click spacings in ms. Source mixing,
measurement bias and stable caller differences compete with any
cross-role prediction. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
questions pulse attribution. No inference of hearing or online labels.

| Key | Extra A feature | B4 target | Direct rival |
| --- | --- | --- | --- |
| sandwich | A4 within closed A2–A3 | B4 within closed B2–B3 | frequency among 15 nearest absolute B3−B2 steps |
| precision | negative total absolute change A1–4 | −abs(B4−2B3+B2) | assume B4=B3 |
| center | mean minus median A1–4 | absolute B4 error of B1–3 median minus that of B1–3 mean | zero gain |

Use the 18 original timing and pulse predictors. Add both absolute
B steps, abs(B3−2B2+B1), absolute B1–3 mean-minus-median, P total
absolute change, A median and its absolute difference from P median.
Keep these fixed and add one cue. Fit both models leaving out each
date, standardizing to training population SD (unit if below 1e−12),
ridge penalty 10 and free intercept. Clip sandwich to [0,1] and use
Brier, otherwise absolute loss without clipping. Compare additionally
to training frequency or median and the same fitted cue model with
each other A on that date in turn, replacing all A pulse inputs,
keeping timing fixed and averaging losses over replacements. Break
neighbor ties by B row. Average within dates then dates equally.

Repeat after greedily removing shared calls in B order per date,
dropping singleton dates. Separately score later dates trained only
on earlier dates with ≥30 training rows on ≥5 dates. These reuse
recordings. Support needs 30 scored triples, five dates, and eight
per binary class. Retire each supported prediction if the mean
slope is nonpositive or it fails to beat any main rival, or loses
to history in either supported sensitivity. Advance only if ≥1%
better than all main rivals with positive gains in each scored-date
omission, both sensitivities supported and better than history,
and lower 95% paired date bootstrap bound above zero against history
(9,999 resamples of fixed scores, seed 4001). Otherwise open. Preserve
screen values, show counterexamples and verify separately. No
adjustment for selection or claims of independent replication.
