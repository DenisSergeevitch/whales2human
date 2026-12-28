# Opening-Tempo to Closing-Gap Scaling Within Identified Whales and Matched Coda Types

**Verdict:** **`REPLICATED_BOTH`** under the pre-registered decision rule (`S19A_FOCAL_BY_IDN_TYPE`: `Delta_MAE = +0.073758`, 95% date-bootstrap CI `[+0.038083, +0.109814]`, pooled within-cell `beta = +0.605776`, 95% date-cluster refit CI `[+0.578952, +0.710039]`, `p_null = 0.0050`; `S01_NAMED_BY_IDN_TYPE`: `Delta_MAE = +0.044005`, 95% date-bootstrap CI `[+0.030239, +0.059142]`, pooled within-cell `beta = +0.555126`, 95% date-cluster refit CI `[+0.492934, +0.589455]`, `p_null = 0.0050`).

> **Scope & Non-Independence Caveat:** This is a **retrospective, length-conditioned** reanalysis of familiar Dominica coda catalogues (`S19A` and `S01`), **not** an online causal prefix forecast and **not** an independent-population replication. All `13/13` `S19A` primary dates also appear in `S01`'s `56` named-whale dates. Both `m = nClicks − 1` and the coda-type label require knowing the completed coda. This analysis makes zero claim about listener response or meaning.

- **Owner:** `@lebedevilya` · **Date:** 2026-12-25
- **Parent tracks:** [T-1291](../../theories/failed/opening-tempo-closing.md) (`#1291`), [T-1377](../../theories/failed/raw-final-gap-within-type.md) (`#1377`), and `#2850`
- **Frozen plan:** [experiments/opening-tempo-within-whale/plan.md](../../experiments/opening-tempo-within-whale/plan.md) committed before scoring (`77f848578`)
- **Primary scorer:** [experiments/opening-tempo-within-whale/score.py](../../experiments/opening-tempo-within-whale/score.py) → [results.json](../../experiments/opening-tempo-within-whale/results.json)
- **Independent stdlib verifier:** [experiments/opening-tempo-within-whale/check.py](../../experiments/opening-tempo-within-whale/check.py) (zero imports from `score.py`; `CHECK PASS`, max deterministic diff `3.553e-15 < 1e-9`)
- **Stage / progress bar:** Exploratory within-caller timing reanalysis on familiar Dominica recordings; `README.md` discovery table and `assets/progress.json` unchanged.

## 1. Pinned Inputs, Data Hygiene, and Overlap Accounting

- **S19A** (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): `3,933` total rows; `2,510` excluded (`Focal != 1`), `67` excluded (`nClicks` outside `4..10`), `0` excluded (unclassified `guy_coda_type`), `11` excluded (missing or `< 0.015 s` ICI), `0` excluded (bad date). `619` focal rows had Hebrew-month dates normalized to ISO `yyyy-mm-dd`. Of `1,345` eligible focal rows, tag-day (`Tag[:-1]`) cross-tag deduplication at `<= 0.002 s` flagged `109` rows across `58` pairs (`57` dropped under keep-one; `109` dropped under drop-both). Zero keep-one focal rows had `IDN <= 0` (`0`). All `157` rows on `sw133b` had `Focal != 1`, so `S19A_FOCAL_NO_SW133B` is identical to `S19A_FOCAL_BY_IDN_TYPE` (`n = 1,288`).
- **S01** (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`): `8,719` total rows; `0` excluded (bad date after `/`→`-` normalization), `118` excluded (`nClicks` outside `4..10`), `564` excluded (`*-NOISE` / unclassified `CodaType`), `13` excluded (missing or `< 0.015 s` ICI), leaving `8,024` eligible rows (`2,782` with `IDN > 0`, `7,175` in `EC1`, `849` in `EC2`).
- **Dominica date overlap:** All `13/13` dates in `S19A_FOCAL_BY_IDN_TYPE` also appear in `S01_NAMED_BY_IDN_TYPE` (`56` dates total).

## 2. Main LODO Results (`y = ln(ICI_m)` vs. Disjoint `x_open = ln(mean(ICI_1..ICI_{m-2}))`)

Target is raw `y = ln(ICI_m)` (`m = nClicks − 1`); predictor is strictly disjoint `x_open = ln(mean(ICI_1..ICI_{m-2}))` (skipping the adjacent penultimate gap `ICI_{m-1}`). Equal-date LODO compares training cell mean `M0` against pooled within-cell OLS `M1` (`+ beta * (x − x_c)`). `Delta_MAE = MAE_0 − MAE_1` (positive favors `M1`). `beta` 95% CIs are computed by **date-cluster refit bootstrapping** (`B = 1,000`, resampling dates with replacement and refitting `beta` from scratch on each draw). `p_null` is the one-sided upper-tail `p`-value from `199` within-`(date, cell)` last-gap shuffles.

| Subset | Role | Rows (`scored / abst`) | Dates (`scored / tot`) | `MAE_0` | `MAE_1` | `Delta_MAE` [95% Date Boot CI] | Dates Won | Pooled `beta` [95% Cluster-Refit CI] | Shuffle Null Mean ± SD | `p_null` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S19A_FOCAL_BY_IDN_TYPE` | primary | 1,288 (455 / 833) | 10 / 13 | 0.140246 | 0.066488 | **+0.073758** [+0.038083, +0.109814] | 9/10 | **+0.605776** [+0.578952, +0.710039] | +0.004664 ± 0.003132 | **0.0050** |
| `S19A_FOCAL_DROP_BOTH_DUPS` | sensitivity | 1,236 (447 / 789) | 10 / 13 | 0.140618 | 0.066591 | **+0.074028** [+0.038688, +0.110084] | 9/10 | **+0.606355** [+0.579411, +0.716113] | +0.004460 ± 0.003205 | **0.0050** |
| `S19A_FOCAL_NO_SW133B` | sensitivity | 1,288 (455 / 833) | 10 / 13 | 0.140246 | 0.066488 | **+0.073758** [+0.038083, +0.109814] | 9/10 | **+0.605776** [+0.578952, +0.710039] | +0.004664 ± 0.003132 | **0.0050** |
| `S01_NAMED_BY_IDN_TYPE` | primary | 2,782 (2,018 / 764) | 49 / 56 | 0.123854 | 0.079850 | **+0.044005** [+0.030239, +0.059142] | 40/49 | **+0.555126** [+0.492934, +0.589455] | +0.015322 ± 0.001161 | **0.0050** |
| `S01_EC1_BY_TYPE` | clan_sensitivity | 7,175 (7,173 / 2) | 91 / 91 | 0.142429 | 0.118811 | **+0.023618** [+0.014255, +0.032909] | 64/91 | **+0.506167** [+0.450217, +0.553548] | +0.009497 ± 0.000523 | **0.0050** |
| `S01_EC2_BY_TYPE` | clan_sensitivity | 849 (822 / 27) | 6 / 6 | 0.108396 | 0.053929 | **+0.054467** [+0.041993, +0.065840] | 6/6 | **+0.704223** [+0.655277, +0.783105] | +0.002553 ± 0.001040 | **0.0050** |

**Key numerical observations:**
1. **Strong sub-proportional within-whale scaling (`beta ≈ 0.55–0.61`, not `1.0`):** In both primary within-whale subsets, `M1` cuts equal-date LODO MAE substantially (`S19A`: `0.140246` → `0.066488`, `Delta_MAE = +0.073758`, winning `9/10` dates; `S01`: `0.123854` → `0.079850`, `Delta_MAE = +0.044005`, winning `40/49` dates). All 199 within-`(date, cell)` last-gap shuffles fell far below observed `Delta_MAE` (`n_ge_obs = 0`, `p_null = 0.0050`, excess over null mean `+0.069094` in `S19A` and `+0.028683` in `S01`). Consistent with [T-1377](../../theories/failed/raw-final-gap-within-type.md), the scaling is clearly **sub-proportional** (`beta` 95% cluster-refit CIs stay well below `1.0`).
2. **Sensitivity & clan checks all hold:** Dropping both participants in every `S19A` cross-tag duplicate pair (`S19A_FOCAL_DROP_BOTH_DUPS`, `n = 1,236`) leaves the result essentially unchanged (`Delta_MAE = +0.074028`, `beta = +0.606355`, `p_null = 0.0050`). Both `S01` clan-level matched-type subsets also pass (`EC1`: `Delta_MAE = +0.023618`, `beta = +0.506167`, `64/91` dates won; `EC2`: `Delta_MAE = +0.054467`, `beta = +0.704223`, `6/6` dates won).
3. **High single-date cell abstention in `S19A` LODO:** In `S19A_FOCAL_BY_IDN_TYPE`, `833` of `1,288` focal rows (`3` of `13` dates) abstain from LODO because many `(IDN, guy_coda_type)` cells appear on only one tag date (e.g., `5586|1+1+3` has 275 rows on 1 date). `S01_NAMED_BY_IDN_TYPE` has much broader multi-date coverage (`2,018/2,782` rows scored across `49/56` dates).

## 3. Per-Cell Slope Heterogeneity and Counterexamples (`n_cell >= 10`)

Pooling a single slope `beta` does not imply uniform scaling across every whale or coda type. Below is the per-cell OLS slope distribution across all qualifying cells (`n_c >= 10`, `S_xx > 1e-8`):

| Subset | Qualifying Cells | `beta_c > 0` | Median `beta_c` | IQR `[Q25, Q75]` | Range `[Min, Max]` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `S19A_FOCAL_BY_IDN_TYPE` | 23 | 18/23 (78.3%) | +0.6126 | [+0.2580, +0.7946] | [−1.2923, +1.7288] |
| `S19A_FOCAL_DROP_BOTH_DUPS` | 22 | 18/22 (81.8%) | +0.6368 | [+0.4709, +0.8153] | [−1.2923, +2.0171] |
| `S19A_FOCAL_NO_SW133B` | 23 | 18/23 (78.3%) | +0.6126 | [+0.2580, +0.7946] | [−1.2923, +1.7288] |
| `S01_NAMED_BY_IDN_TYPE` | 47 | 36/47 (76.6%) | +0.4713 | [+0.2145, +0.6248] | [−1.2923, +1.6038] |
| `S01_EC1_BY_TYPE` | 21 | 13/21 (61.9%) | +0.2815 | [−0.1077, +0.6025] | [−0.3651, +1.1037] |
| `S01_EC2_BY_TYPE` | 8 | 8/8 (100.0%) | +0.8067 | [+0.7160, +0.9900] | [+0.5466, +2.0707] |

### S19A Primary (`(IDN, guy_coda_type)`): Largest Cells and Negative-Slope Counterexamples

| Category | Cell | `n` | Dates | `beta_c` | Pearson `r_c` |
| --- | --- | ---: | ---: | ---: | ---: |
| Largest | `5586|1+1+3` | 275 | 1 | +0.5617 | +0.7797 |
| Largest | `5151|1+1+3` | 213 | 3 | +0.5307 | +0.8826 |
| Largest | `5560|1+1+3` | 105 | 1 | +0.6126 | +0.5755 |
| Largest | `5759|5R1` | 45 | 2 | +0.5289 | +0.2720 |
| Largest | `5586|5R1` | 42 | 1 | +0.6624 | +0.5802 |
| Lowest slope | `5720|5R1` | 12 | 1 | −1.2923 | −0.5871 |
| Lowest slope | `5987|5R1` | 25 | 2 | −0.9548 | −0.3710 |
| Lowest slope | `5560|5R1` | 23 | 1 | −0.5271 | −0.4202 |

### S01 Primary (`(IDN, CodaType)`): Largest Cells and Negative-Slope Counterexamples

| Category | Cell | `n` | Dates | `beta_c` | Pearson `r_c` |
| --- | --- | ---: | ---: | ---: | ---: |
| Largest | `5586|1+1+3` | 270 | 1 | +0.5681 | +0.7959 |
| Largest | `5151|1+1+3` | 217 | 3 | +0.5360 | +0.8803 |
| Largest | `5722|4D` | 169 | 13 | +0.2390 | +0.1562 |
| Largest | `5560|1+1+3` | 156 | 8 | +0.5764 | +0.7689 |
| Largest | `5978|1+1+3` | 130 | 6 | +0.4359 | +0.8164 |
| Lowest slope | `5720|5R1` | 12 | 1 | −1.2923 | −0.5871 |
| Lowest slope | `5987|5R1` | 58 | 6 | −0.7741 | −0.3081 |
| Lowest slope | `5562|5R1` | 66 | 5 | −0.6993 | −0.3846 |

**Counterexample note:** In `S19A_FOCAL_BY_IDN_TYPE`, the steepest negative slopes occur in `5R1` cells (`5720|5R1`, `5987|5R1`, `5560|5R1`), whereas `1+1+3` cells show consistently strong positive slopes (`+0.45` to `+1.73`). Similar type-specific heterogeneity appears in `S01_NAMED_BY_IDN_TYPE` (`36/47` cells positive; `11/47` negative). Thus, the pooled `beta ≈ 0.56–0.61` is an average over genuinely heterogeneous coda-type and individual slopes, not a universal constant.

## 4. Date-Level Extremes (Primary Subsets)

| Subset | Extreme | Date | Scored Rows | Fold `beta` | `MAE_0` | `MAE_1` | `Delta_MAE` |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `S19A_FOCAL_BY_IDN_TYPE` | Worst | 2016-05-12 | 28 | +0.5945 | 0.1089 | 0.1120 | −0.0031 |
| `S19A_FOCAL_BY_IDN_TYPE` | Worst | 2015-04-01 | 48 | +0.6095 | 0.0761 | 0.0740 | +0.0021 |
| `S19A_FOCAL_BY_IDN_TYPE` | Best | 2015-04-10 | 25 | +0.6031 | 0.2250 | 0.0449 | +0.1801 |
| `S19A_FOCAL_BY_IDN_TYPE` | Best | 2016-05-13 | 14 | +0.6050 | 0.2035 | 0.0371 | +0.1664 |
| `S01_NAMED_BY_IDN_TYPE` | Worst | 2008-02-13 | 7 | +0.5561 | 0.0914 | 0.1423 | −0.0508 |
| `S01_NAMED_BY_IDN_TYPE` | Worst | 2008-03-27 | 2 | +0.5553 | 0.0510 | 0.0777 | −0.0267 |
| `S01_NAMED_BY_IDN_TYPE` | Best | 2015-04-10 | 76 | +0.5459 | 0.2515 | 0.0703 | +0.1813 |
| `S01_NAMED_BY_IDN_TYPE` | Best | 2008-05-04 | 61 | +0.5432 | 0.2550 | 0.0866 | +0.1685 |

## 5. What This Establishes, What It Does Not, and Next Step

1. **What it establishes:** Even when (a) targeting raw `ln(ICI_m)` directly (eliminating the ratio-denominator artifact from `T-1291`), (b) using a strictly disjoint opening predictor `ln(mean(ICI_1..ICI_{m-2}))` that skips the adjacent penultimate gap `ICI_{m-1}`, (c) conditioning on matched `(IDN, coda_type)` within identified single whales, and (d) guarding against cross-tag duplicates and date clustering, opening tempo positively predicts the closing gap out-of-sample across held-out dates in both Dominica catalogues (`beta ≈ 0.56–0.61`, `p_null = 0.0050`).
2. **What it does NOT establish:** Because `m = nClicks − 1` and coda types are known only after the coda ends, this is a **retrospective, length-conditioned** characterization — not an online causal prefix forecast. Because `S19A` and `S01` share `13/13` `S19A` dates in Dominica, this is **not** independent-population replication. And because `~22–23%` of qualifying `(IDN, type)` cells have negative slopes (notably several `5R1` cells), scaling is heterogeneous across coda types and callers.
3. **Next step:** Test this sub-proportional opening-to-closing scaling (a) in an **independent ocean/population** with caller grouping (e.g., unseen Mediterranean or Pacific single-caller deployments), and (b) under a strictly **causal prefix formulation** (predicting the next gap or remaining duration from `ICI_1..ICI_k` without knowing final `nClicks` or retrospective `CodaType`).

## 6. Exact Replay Commands

Keep `S19A` and `S01` outside the checkout (let `$D` point to the inputs directory):

```sh
python3 -I experiments/opening-tempo-within-whale/score.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  "$D/S01/DominicaCodas.csv" \
  --out experiments/opening-tempo-within-whale/results.json

python3 -I experiments/opening-tempo-within-whale/check.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  "$D/S01/DominicaCodas.csv" \
  --results experiments/opening-tempo-within-whale/results.json
```
