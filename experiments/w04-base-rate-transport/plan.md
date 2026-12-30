# W04 · Do fourth-click probabilities travel with the local mild rate?

2026-12-29 · @SeiOkami with Codex · exploratory reuse of [W04](../../discoveries/fourth-click.md).

## Question and input

At the fourth click of the calling whale's annotated coda, forecast whether it will reach seven. W04 requires both initial gaps to be at least 220 ms and the third gap to be in [15, 160) ms. Sharp means the third gap is shorter than one third of the mean of the first two. Other eligible openings are mild. The input already applies the launch rules. The caller is unidentified and no recipient is assigned.

Does a sharp coda carry a stable absolute probability, or does the change in odds travel better across collections with different mild continuation rates? A third possibility is that local prevalence alone forecasts better. [T-28](https://github.com/DenisSergeevitch/whales2human/pull/28) tested lift over same-date matched peers and [T-197](https://github.com/DenisSergeevitch/whales2human/pull/197) tested birth leverage. This compares forecast errors with target-date outcomes excluded from fitting.

Use only [the published date counts](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/fourth-by-day.csv), SHA-256 `3de3ff597dc7d3962c66cfab909993a2fbf16572fb127cbcf119f39296637843`. All records were used by W04. The three targets are Dominica (S01 development, April 2014 and March 2015), historical (S01, table days in 2005–2010), and May (S04, 20 and 23 May 2018). Birth (S05, 8 July 2023) is training-only because it has no other date. Exclude Pacific, Galápagos and 16 April 2014 entirely. The last exclusion avoids the unresolved timing of marks after tag release. No source files, chronology within a date, caller labels or new encounters are used. Keep date as the grouping unit and stop if the retained table repeats a date across collections.

## Fixed comparisons

For a sharp call on each target date with sharp cases, pool both class counts from all dates in the other retained collections. Pool mild counts separately on the target collection's other dates. Stop if either external class or the local mild pool has no calls. For all pools use the smoothed rate (sevens + 0.5) / (calls + 1).

- Absolute forecast: external sharp rate.
- Adjusted forecast: multiply local mild odds by external sharp odds divided by external mild odds. Convert odds to probability.
- Local-only forecast: local mild rate.

Score the three probabilities on the same sharp calls using mean squared binary prediction error. Report class totals, date counts, folded predictions and losses, errors by collection and the equal-date mean loss. Compare paired date gains (other loss minus candidate loss). Use 10,000 paired resamples drawing the same number of dates with replacement, Python Random(261229), and sorted zero-based entries 249 and 9749 as the 95% interval. Predictions stay fixed in this calculation. Refit and rescore separately without birth and without the scored date with most sharp calls (earliest date breaks a tie).

Require at least 30 scored sharp calls on five dates. Support a candidate only if its mean loss beats both rivals, both intervals lie strictly above zero and both sensitivity runs retain both gains. Otherwise report unresolved. Stop after these comparisons. The same annotated outcomes informed W04; date variation, annotation practice and repertoire remain confounded.

Replay with `python -I experiments/w04-base-rate-transport/check.py`. Verify the pinned table and recompute the critical probabilities and losses independently.
