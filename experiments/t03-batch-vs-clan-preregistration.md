# T03 pre-registration: annotation batch or biological clan?

Exploratory analysis registered before running the decomposition. Owner @metravod; pull request [#206](https://github.com/DenisSergeevitch/whales2human/pull/206). This document preserves the selected plan and the operational details needed to execute it without ambiguity. It does not introduce a new biological replication: the launch analysis already scored the W01 outcomes in S01–S05, so every result here is a sensitivity/diagnostic reanalysis of previously seen annotations.

## Question

In W01/F03, does the tail after the first within-call slowing of at least 100 ms — especially immediate termination with zero clicks remaining — track the annotation batch (`loc × year`, and indirectly the annotating pipeline) or the biological clan (`clan_name`)?

Competing explanations:

- **E1, annotation batch.** Batch explains additional date-level variation beyond clan, immediate endings shift across batches within a clan, and the internal-interval tail (`G_cliff`) or the independent Galápagos team exposes a cutting-rule difference.
- **E2, biological clan / structural rule.** Clan explains at least as much as batch, the batch effect is absent or fragile, and the W01 matched-peer advantage survives within most adequately sampled batches.

## Frozen acoustic rule and prediction time

Use `experiments/closing.py` unchanged. Eligibility is determined only by the first eight gaps through click nine. The trigger is the first gap of at least 100 ms ending at click nine or later. The information after the click closing that gap is hidden until scoring. The horizon is the annotated end of the coda.

Endpoints:

1. `Y_imm`: one if zero clicks remain after the trigger (`rem == 0`).
2. `Y_w01`: one if at most two clicks remain (`rem <= 2`).
3. `Delta_w01`: `Y_w01` minus the same-date matched-peer expectation, using the launch matching rule (`dt <= 100 ms`, `dp <= 10 ms`, up to three nearest peers ranked by `dt + 4*dp`; outcome is never used in ranking).
4. `G_cliff`: for eligible calls, the distribution of internal gaps from gap 8 onward (`gaps[7:]`, the first interval ending at click nine and later). Report pooled median, 95th percentile and maximum. For inferential contrasts, first take the 95th percentile within each date and compare date-level values weighted by the number of contributing internal gaps.

## Eligibility, exclusion and independence unit

The unit of statistical independence is a recording date. Codas from the same date are never treated as independent trials.

- S02 is primary. Rows require a parseable date, location, year and at least the W01 eligibility inputs. Rows missing `clan_name` remain in an explicit missing-clan sensitivity rather than being silently dropped.
- Primary batch labels are exactly `"{loc}-{year}"`; no manual merging occurs in the decomposition.
- S03 is a secondary cross-team Galápagos diagnostic. It is not a gate requiring twenty or more forecasts.
- S01 is descriptive only and strictly limited to the seven development dates. The six spent dates from 2015-04-01 onward are never loaded into this analysis. S05 is also descriptive only.
- Existing launch deduplication rules apply to S01. In S02, S03 and S05 exact duplicate `(date, gaps)` rows are counted and reported; no such rows are silently used as independent evidence in sensitivity checks.
- A call with no qualifying 100 ms gap abstains as `no forecast`. A forecast without same-date peers abstains only from `Delta_w01`.
- A contrast cell with fewer than two dates or fewer than ten forecasts is excluded from that contrast and its actual count is printed.

## Decomposition and comparisons

For each binary endpoint, aggregate scored forecasts to a date-level proportion. Fit weighted additive categorical least-squares models by exact normal-equation projection, with date weights equal to its number of forecasts. Define:

- `R2(batch | clan) = (SSE(y ~ clan) - SSE(y ~ clan + batch)) / SSE(y ~ clan)`
- `R2(clan | batch) = (SSE(y ~ batch) - SSE(y ~ clan + batch)) / SSE(y ~ batch)`
- `T_var = R2(batch | clan) - R2(clan | batch)`

The equal-weight-per-date version is a co-primary sensitivity, not a replacement. Report both weighted and equal-weight values before interpreting either.

Null controls use 10,000 deterministic date-cluster permutations. For the batch null, permute batch labels among whole dates within each clan and compute `R2(batch | clan)` and `T_var`. For the clan null, permute clan labels among whole dates within each batch. Because a partial `R2` is nonnegative and E1 predicts an excess of batch explanatory power, its randomization p-value is the upper tail, `(1 + count(null >= observed))/(1 + permutations)`. `T_var` and the two-group contrasts use two-sided empirical-tail p-values, `min(1, 2 * min(P(null <= observed), P(null >= observed)))`, with the same plus-one correction. The clan-null and both `T_var` permutation distributions are reported beside the primary batch null.

Uncertainty uses 10,000 date-cluster bootstrap resamples. Report percentile 95% intervals for `Y_imm`, `Y_w01`, `Delta_w01` and `T_var`, and the date/batch decomposition tables needed to audit the estimate.

## Fixed contrasts

Primary batch labels remain unmerged except where this plan explicitly permits adjacent-season grouping:

1. Within PALI: `ESP-2000` versus `GAL-2013`; and `ESP-2000` versus `GAL-2014` if the latter qualifies.
2. Within SH: adjacent `JPN_Og-2007`/`JPN_Og-2008` combined versus adjacent `GAL-2013`/`GAL-2014` combined; if `MID-2013` has at least two dates, also report its pairwise comparisons with those two groups. The upstream shorthand `JPN` is resolved to the only S02 SH Japanese location code, `JPN_Og`; this is a label resolution, not a threshold or outcome change.
3. Within RI: adjacent `JPN_Ku-2007`/`JPN_Ku-2008` combined versus `GAL-1985` and versus `SOC-1999`, plus `GAL-1985` versus `SOC-1999` when cells qualify.
4. Within batch `GAL-2013`: PALI versus all non-PALI clans, with individual clan cells tabulated.
5. Cross-team Galápagos diagnostic: S03 versus all S02 GAL rows, reporting `Y_imm`, `Y_w01` and `G_cliff`. Because dates and sampling frames differ, this is descriptive unless a defensible overlapping population subset is explicit in the output.

For a two-group contrast, the statistic is the difference in weighted date-level proportions for `Y_imm`/`Y_w01` or weighted date-level 95th-percentile internal gaps for `G_cliff`. Batch contrasts permute whole-date batch labels within the clan; the within-`GAL-2013` clan contrast permutes whole-date clan labels within the batch. Report exact numerators, denominators, dates and two-sided cluster permutation p-values.

## Sensitivity and decision thresholds

Recompute `T_var`, permutation evidence and `Delta_w01` after: (a) removing the largest S02 date by forecast count; (b) removing the largest batch; (c) removing the largest clan; (d) changing from forecast-count weights to equal date weights; and (e) coding missing `clan_name` as an explicit category. Also report leave-one-date-out `T_var` range and whether its sign flips.

- **Support E1:** `T_var > 0` for `Y_imm` or `Y_w01`; batch-null `p < 0.01` for `R2(batch | clan)`; `R2(batch | clan) >= 2 * R2(clan | batch)`; effect remains `p < 0.05` after removing the largest date and largest batch; and at least two of the three within-clan contrast families show a significant (`p < 0.05`) shift in `Y_imm` or `G_cliff`.
- **Support E2:** `T_var <= 0` or the batch-null p-value is at least 0.10 for both endpoints; positive `Delta_w01` persists in at least 75% of qualified batches (at least three dates and at least ten matched forecasts); and `G_cliff` does not show a batch-specific cutting cliff.
- **Inconclusive:** fewer than two within-clan contrast families meet cell minima; `0.01 <= p < 0.10`; the sign of `T_var` flips under largest-date/batch removal or equal date weighting; or only `Y_imm` shifts while neither `G_cliff` nor S03-versus-S02-GAL separates annotation cutting from cultural drift.

## Required output

`experiments/t03_batch_vs_clan.py` must use only the Python standard library, check SHA-256 before reading source CSVs, never write source data into the repository, and print:

1. Launch-control totals exactly comparable with `closing.py` for S02 and S03, plus descriptive S01/S05 totals when those files are supplied.
2. Attrition at every level: rows, eligible, no forecast, forecasts, missing clan, matched forecasts, dates, batches and clans.
3. `(batch, clan)` cell table with dates, eligible, forecasts, `Y_imm` and `Y_w01` with 95% cluster intervals, matched `Delta_w01`, and internal-gap median/P95/maximum.
4. All misses with `rem >= 3`, including source row locator, date, batch, clan, coda type where present, trigger click `k`, trigger gap in milliseconds and remaining clicks.
5. Individual counterexample rows with full ICI vectors for long continuations and contrasting batch-specific `G_cliff` behavior.
6. Verification values and the exact commands needed to reproduce the analysis.

No threshold in this plan may be altered after inspecting outcome-dependent output. Any additional check is exploratory and must be labeled as such.
