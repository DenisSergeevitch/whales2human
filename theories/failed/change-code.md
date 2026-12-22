# Does a second past tempo change improve the forecast of the next?

T-720 · [#720](https://github.com/DenisSergeevitch/whales2human/pull/720) · [T02](../../theories/current/shared-rhythm.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** Two changes saved .00704 bits per Pacific prediction against one and .00039 in Galápagos. The Pacific gate was .01.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/e7af808821a0c59def74f76316123b5168da5ab6/experiments/change-code-plan.md) · [Code](../../experiments/change_code.py) · [Replay](../../experiments/README.md#change-code)

[#84](https://github.com/DenisSergeevitch/whales2human/pull/84) forecast continuous timing, [#676](https://github.com/DenisSergeevitch/whales2human/pull/676) addressed unseen shapes and [#698](https://github.com/DenisSergeevitch/whales2human/pull/698) tested a clock. Here the target is a three-way change within a call, conditional on continuation. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–2012, Sharma et al., DSWP and CETI at `7228c8e`. [S02](../../SOURCES.md#s02-pacific-codas) Pacific v2, Hersh et al. and archive teams. [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos, Beguš 2026. Dataset licenses unclear. No input files included. Use calendar dates, excluding 37 incomplete or inconsistent S02 dates. For S03 infer length from the last nonzero gap column. Within each date and length, ignore later rows within 2 ms on every gap of an already retained row. This can remove genuinely similar calls and leave alternate views.

## Forecast at clicks four through eight

Use the last gap and its position to predict whether the next gap will be shorter, similar or longer. A ratio below 1/1.10 is shorter, above 1.10 longer. The three pace bins split at 100 and 250 ms, inclusive on the high side. Add one count per target to the training frequencies in each position and pace bin. Refine with the latest change by adding nine times the parent probabilities to the finer counts. Repeat with the change before that. For a placebo, split by CSV line parity instead of that earlier change. File order could carry structure, so parity need not be random.

Fit only S01, 6,516 changes in 4,292 calls on 80 dates. Require at least five marks. The 15 ms floor on the first four gaps removed 12, 58 and 5 rows in S01–S03. The copy screen removed another 76, 481 and 1. Stopping at a later subthreshold gap lost 1, 36 and 3 opportunities. No final length or future timing enters the features. Score negative log base two of observed probability, averaging changes per row, rows per date, then dates equally. Lower is better.

| Panel | Changes / calls / dates | Pace | Latest | Two | Parity | Two vs latest wins / ties / losses |
|---|---:|---:|---:|---:|---:|---:|
| S02 | 38,146 / 16,115 / 233 | 1.84979 | 1.56354 | 1.55650 | 1.56248 | 24,716 / 666 / 12,764 |
| S03 | 847 / 379 / 23 | 1.86921 | 1.60308 | 1.60269 | 1.61075 | 435 / 50 / 362 |

Support exceeded 200 calls over ten dates per archive. Two changes beat pace and parity on both test panels. The Pacific saving stayed positive across 21 year omissions (.00224 to .01623 bits) and without 9 April 2000 (.00744, 1,630 rows removed). It missed the required .01. Central 95% paired date limits over 10,000 draws, seed 715, were −.01640 to .02792 in S02 and −.05249 to .05393 in S03. Omitting 15 February 2023, the largest S03 date (27 rows), leaves a saving of +.00067 bits (1.62304801 minus 1.62237749). The earlier −.00679 used the parity column in place of the two-change column.

## What the average hides

Pooling by opportunity, two changes lost at gap four on both panels (1.42440 vs 1.40996 on S02, 1.63246 vs 1.60586 on S03). They won at gap five (1.29318 vs 1.35658 and 1.56811 vs 1.59878). But Pacific line 3 at gap five cost 3.33536 bits against 3.04965. Later positions select longer calls. The replay prints all five positions. A second pandas and SciPy implementation rematched rows, grouped training outcomes into count tables and normalized all three probabilities at once. Every target and all four losses agreed to rounding on all 38,993 test changes.

## Limits and next test

Selection and copy screening use completed annotations. Dates can share animals. S02 also includes Galápagos recordings. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. The archive split tests transfer, without identifying memory mechanisms or responses to another animal. Test a fixed history model on new dates with blind boundaries.
